// P09 lab firmware: synthetic telemetry from ESP32-C3 to an authorized local Pi broker.
// No physical sensor or actuator is assumed. Do not use real/personal telemetry.
#include <WiFi.h>
#include <PubSubClient.h>
#include "secrets.h"  // Copy secrets.example.h to secrets.h and fill locally; do not submit it.

WiFiClient wifiClient;
PubSubClient mqttClient(wifiClient);
char topicName[96];
uint32_t seqNo = 0;
uint32_t lastPublishMs = 0;
uint32_t droppedMessages = 0;
const uint32_t PUBLISH_INTERVAL_MS = 1000;

float noise(float span) {
  return ((float)random(-1000, 1001) / 1000.0f) * span;
}

void connectWifi() {
  if (WiFi.status() == WL_CONNECTED) return;
  Serial.printf("Connecting to lab Wi-Fi: %s\n", WIFI_SSID);
  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.printf("\nWi-Fi connected; device IP=%s\n", WiFi.localIP().toString().c_str());
}

void connectMqtt() {
  while (!mqttClient.connected()) {
    if (WiFi.status() != WL_CONNECTED) connectWifi();
    Serial.printf("Connecting to local MQTT broker %s:1883 ...\n", MQTT_HOST);
    if (mqttClient.connect(DEVICE_ID, MQTT_USER, MQTT_PASSWORD)) {
      Serial.println("MQTT connected");
    } else {
      Serial.printf("MQTT connect failed, state=%d; retry in 3 s\n", mqttClient.state());
      delay(3000);
    }
  }
}

void setup() {
  Serial.begin(115200);
  delay(300);
  randomSeed((uint32_t)esp_random());
  snprintf(topicName, sizeof(topicName), "asd/p09/%s/telemetry", DEVICE_ID);
  mqttClient.setServer(MQTT_HOST, 1883);
  mqttClient.setBufferSize(256);
  connectWifi();
  connectMqtt();
  Serial.printf("Publishing synthetic readings to %s every %lu ms\n",
                topicName, (unsigned long)PUBLISH_INTERVAL_MS);
}

void loop() {
  connectWifi();
  if (!mqttClient.connected()) connectMqtt();
  mqttClient.loop();

  const uint32_t now = millis();
  if (now - lastPublishMs < PUBLISH_INTERVAL_MS) return;
  lastPublishMs = now;

  // Cycle through three synthetic regimes. The regime/label is NOT sent in telemetry.
  const uint8_t regime = (seqNo / 10) % 3;
  float tempC, humidity, vibration, soundDb;
  if (regime == 0) {
    tempC = 22.0f + noise(2.1f); humidity = 45.0f + noise(6.5f);
    vibration = 0.12f + noise(0.16f); soundDb = 35.0f + noise(7.0f);
  } else if (regime == 1) {
    tempC = 27.0f + noise(2.1f); humidity = 56.0f + noise(6.5f);
    vibration = 0.43f + noise(0.16f); soundDb = 49.0f + noise(7.0f);
  } else {
    tempC = 33.0f + noise(2.1f); humidity = 69.0f + noise(6.5f);
    vibration = 1.05f + noise(0.18f); soundDb = 66.0f + noise(7.0f);
  }
  if (humidity < 0) humidity = 0; if (humidity > 100) humidity = 100;
  if (vibration < 0) vibration = 0;
  if (soundDb < 0) soundDb = 0; if (soundDb > 100) soundDb = 100;

  char payload[220];
  snprintf(payload, sizeof(payload),
    "{\"device_id\":\"%s\",\"seq\":%lu,\"ts_ms\":%lu,"
    "\"temperature_c\":%.3f,\"humidity_pct\":%.3f,"
    "\"vibration_rms\":%.4f,\"sound_db\":%.3f}",
    DEVICE_ID, (unsigned long)seqNo, (unsigned long)now,
    tempC, humidity, vibration, soundDb);

  const bool sent = mqttClient.publish(topicName, payload, false);
  if (!sent) droppedMessages++;
  Serial.printf("seq=%lu publish=%s dropped=%lu payload=%s\n",
    (unsigned long)seqNo, sent ? "ok" : "failed",
    (unsigned long)droppedMessages, payload);
  seqNo++;
}
