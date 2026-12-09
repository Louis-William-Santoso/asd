"""Read mosquitto_sub -v lines, run local inference, report receiver-side latency."""
import argparse
import json
import math
import statistics
import sys
import time
from pathlib import Path

FEATURES = ["temperature_c", "humidity_pct", "vibration_rms", "sound_db"]


def classify(model, values):
    z = [(v - m) / s for v, m, s in zip(values, model["means"], model["scales"])]
    distances = []
    for label in model["labels"]:
        centroid = model["centroids"][label]
        d2 = sum((a - b) ** 2 for a, b in zip(z, centroid))
        distances.append((d2, label))
    distances.sort()
    best, second = distances[0][0], distances[1][0]
    margin = (second - best) / max(second, 1e-12)
    return distances[0][1], margin


def rule_baseline(values):
    vibration = values[2]
    if vibration >= 0.75:
        return "alert"
    if vibration >= 0.30:
        return "watch"
    return "normal"


def percentile(values, p):
    ordered = sorted(values)
    return ordered[max(0, math.ceil(p * len(ordered)) - 1)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", default="model_centroid.json")
    args = parser.parse_args()
    model = json.loads(Path(args.model).read_text(encoding="utf-8"))
    latencies_ms = []
    messages = 0
    bad = 0
    print("Menunggu MQTT dari stdin; hentikan dengan Ctrl+C untuk ringkasan.", flush=True)
    try:
        for line in sys.stdin:
            rx_ns = time.perf_counter_ns()
            topic, sep, payload = line.strip().partition(" ")
            if not sep:
                bad += 1
                continue
            try:
                message = json.loads(payload)
                values = [float(message[name]) for name in FEATURES]
                predicted, margin = classify(model, values)
                baseline = rule_baseline(values)
            except (ValueError, KeyError, TypeError, json.JSONDecodeError):
                bad += 1
                print(json.dumps({"error": "invalid telemetry payload", "topic": topic}), flush=True)
                continue
            elapsed_ms = (time.perf_counter_ns() - rx_ns) / 1_000_000
            latencies_ms.append(elapsed_ms)
            messages += 1
            result = {
                "topic": topic,
                "device_id": message.get("device_id"),
                "seq": message.get("seq"),
                "predicted_class": predicted,
                "rule_baseline": baseline,
                "centroid_margin_not_probability": round(margin, 4),
                "receiver_parse_to_prediction_ms": round(elapsed_ms, 4),
            }
            print(json.dumps(result, separators=(",", ":")), flush=True)
    except KeyboardInterrupt:
        pass
    if latencies_ms:
        print(json.dumps({
            "summary": True,
            "messages": messages,
            "invalid_messages": bad,
            "receiver_parse_to_prediction_p50_ms": round(statistics.median(latencies_ms), 4),
            "receiver_parse_to_prediction_p95_ms": round(percentile(latencies_ms, 0.95), 4),
            "scope": "host-side parse+inference only; excludes sensor, Wi-Fi, broker queue, and actuation",
        }, separators=(",", ":")), flush=True)
    else:
        print(f"No valid telemetry received; invalid_messages={bad}", flush=True)


if __name__ == "__main__":
    main()
