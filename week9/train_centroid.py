"""Train/evaluate a tiny standardized nearest-centroid classifier (stdlib only)."""
import argparse
import csv
import json
import math
import random
import statistics
from pathlib import Path

FEATURES = ["temperature_c", "humidity_pct", "vibration_rms", "sound_db"]
LABELS = ["normal", "watch", "alert"]


def read_rows(path):
    with Path(path).open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    return [([float(row[key]) for key in FEATURES], row["label"]) for row in rows]


def stratified_split(rows, test_fraction=0.25, seed=42):
    groups = {label: [] for label in LABELS}
    for x, label in rows:
        if label not in groups:
            raise ValueError(f"Unknown label: {label}")
        groups[label].append((x, label))
    rng = random.Random(seed)
    train, test = [], []
    for label in LABELS:
        group = groups[label][:]
        rng.shuffle(group)
        cut = max(1, int(len(group) * (1 - test_fraction)))
        train.extend(group[:cut])
        test.extend(group[cut:])
    rng.shuffle(train)
    rng.shuffle(test)
    return train, test


def fit(train):
    columns = list(zip(*(x for x, _ in train)))
    means = [statistics.fmean(col) for col in columns]
    scales = [statistics.pstdev(col) or 1.0 for col in columns]
    grouped = {label: [] for label in LABELS}
    for values, label in train:
        z = [(v - m) / s for v, m, s in zip(values, means, scales)]
        grouped[label].append(z)
    centroids = {
        label: [statistics.fmean(col) for col in zip(*vectors)]
        for label, vectors in grouped.items()
    }
    return {"format": 1, "features": FEATURES, "labels": LABELS,
            "means": means, "scales": scales, "centroids": centroids}


def predict(model, values):
    z = [(v - m) / s for v, m, s in zip(values, model["means"], model["scales"])]
    distances = []
    for label in model["labels"]:
        c = model["centroids"][label]
        d2 = sum((a - b) ** 2 for a, b in zip(z, c))
        distances.append((d2, label))
    distances.sort()
    margin = (distances[1][0] - distances[0][0]) / max(distances[1][0], 1e-12)
    return distances[0][1], margin


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", default="sensor_room.csv", help="CSV sintetis berlabel")
    parser.add_argument("--out", default="model_centroid.json", help="file model JSON")
    args = parser.parse_args()

    rows = read_rows(args.csv)
    train, test = stratified_split(rows)
    model = fit(train)
    matrix = {actual: {pred: 0 for pred in LABELS} for actual in LABELS}
    correct = 0
    for values, actual in test:
        pred, _ = predict(model, values)
        matrix[actual][pred] += 1
        correct += pred == actual

    Path(args.out).write_text(json.dumps(model, indent=2), encoding="utf-8")
    print(f"Data: {len(rows)} rows | train={len(train)} | held-out={len(test)}")
    print(f"Held-out accuracy: {correct / len(test):.3f} ({correct}/{len(test)})")
    print("Confusion matrix (baris=aktual; kolom=prediksi):")
    print("actual\\pred | " + " | ".join(LABELS))
    for actual in LABELS:
        print(actual + " | " + " | ".join(str(matrix[actual][p]) for p in LABELS))
    print(f"Model tersimpan: {Path(args.out).resolve()}")
    print("Catatan: angka hanya berlaku untuk dataset sintetis dan split ini.")


if __name__ == "__main__":
    main()
