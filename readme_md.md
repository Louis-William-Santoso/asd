# Proyek Edge AI & IoT Sensor Monitoring (UAS ASD)

Proyek ini merupakan implementasi sistem **Edge AI** berbasis **IoT** untuk pemantauan kondisi ruangan secara *real-time*. Sistem ini menggabungkan mikrokontroler **ESP32-C3**, protokol komunikasi **MQTT**, pelatihan model klasifikasi berbasis **Centroid**, layanan inferensi Python, serta orkestrasi container menggunakan **Kubernetes**.

---

## 👥 Anggota Kelompok

| No | Nama Lengkap | NRP |
| :---: | :--- | :---: |
| 1 | Muhammad Sultan Gymnastiar | 160423217 |
| 2 | Louis William Santoso | 160424006 |
| 3 | Oey Mathew Farrel Wiyono | 160424031 |
| 4 | Matthew Lenky Gonawan | 160424055 |
| 5 | Samuel Jose Fernando | 160424135 |

---

## 🏗️ Arsitektur Sistem

Secara garis besar, alur kerja sistem ini terdiri dari beberapa tahapan:
1. **Akuisisi Data & Edge Device (`ESP32-C3`)**: Membaca data sensor ruangan secara berkala dan mengirimkannya melalui protokol MQTT.
2. **Pelatihan Model (`train_centroid.py`)**: Melatih model berbasis *Nearest Centroid* menggunakan dataset `sensor_room.csv` dan mengekspor parameter model ke dalam format ringan `model_centroid.json`.
3. **Inferensi Real-Time (`infer_mqtt.py`)**: Melakukan *subscribe* ke topik MQTT untuk menerima data sensor dari ESP32-C3, lalu menjalankan prediksi menggunakan `model_centroid.json`.
4. **Deployment (`edge-ai-deployment.yaml`)**: Mendefinisikan manifest Kubernetes untuk men-deploy layanan inferensi Edge AI secara terotomatisasi dan skalabel.

---

## 📂 Struktur Direktori

```text
uas-asd/
├── edge-ai-deployment.yaml        # Manifest deployment Kubernetes untuk layanan Edge AI
└── week9/
    ├── edgeai_esp32c3.ino         # Firmware Arduino/C++ untuk ESP32-C3 (sensor & MQTT)
    ├── secrets.example.h          # Template kredensial Wi-Fi dan MQTT broker
    ├── sensor_room.csv            # Dataset historis pembacaan sensor ruangan
    ├── train_centroid.py          # Script pelatihan model centroid
    ├── model_centroid.json        # File model hasil pelatihan (default)
    ├── infer_mqtt.py              # Script inferensi real-time via MQTT
    ├── build_module_v3_docx.py    # Script generator dokumentasi/modul berformat .docx
    └── hasil/
        └── s2/
            └── model_centroid.json # File model hasil pelatihan skenario 2 (s2)
```

---

## 🛠️ Prasyarat

### Perangkat Keras
- Board **ESP32-C3**
- Sensor lingkungan ruangan (sesuai konfigurasi pada `edgeai_esp32c3.ino`)

### Perangkat Lunak
- **Python 3.8+**
- **Arduino IDE** atau **PlatformIO** (dengan board package ESP32 terpasang)
- **MQTT Broker** (seperti Mosquitto, EMQX, atau HiveMQ)
- **Kubernetes** (`kubectl`, Minikube / k3s / Docker Desktop) untuk deployment manifest

---

## 🚀 Cara Menjalankan Proyek

### 1. Pelatihan Model Centroid
Masuk ke direktori `week9` dan jalankan script pelatihan untuk menghasilkan file `model_centroid.json` dari dataset `sensor_room.csv`:

```bash
cd week9
python train_centroid.py
```

### 2. Konfigurasi & Upload Firmware ESP32-C3
1. Salin file template kredensial `week9/secrets.example.h` menjadi `week9/secrets.h`:
   ```bash
   cp week9/secrets.example.h week9/secrets.h
   ```
2. Edit `week9/secrets.h` dan isi SSID Wi-Fi, password Wi-Fi, serta alamat dan kredensial MQTT Broker Anda.
3. Buka `week9/edgeai_esp32c3.ino` menggunakan Arduino IDE, pilih board **ESP32C3 Dev Module**, lalu lakukan *compile* dan *upload*.

### 3. Menjalankan Layanan Inferensi MQTT (Lokal)
Jalankan script `infer_mqtt.py` untuk mulai mendengarkan data dari ESP32-C3 dan melakukan klasifikasi secara *real-time*:

```bash
cd week9
python infer_mqtt.py
```

### 4. Deployment ke Kubernetes
Untuk menjalankan layanan Edge AI di dalam cluster Kubernetes, terapkan file manifest `edge-ai-deployment.yaml`:

```bash
kubectl apply -f edge-ai-deployment.yaml
```

Cek status pod yang berjalan:
```bash
kubectl get pods
```

### 5. Pembuatan Dokumen Modul (Opsional)
Jika ingin men-generate dokumen laporan/modul `.docx` secara otomatis:

```bash
cd week9
python build_module_v3_docx.py
```

---

## 📝 Catatan
- Pastikan file `secrets.h` tidak ikut terunggah ke repositori publik (tambahkan ke `.gitignore`) agar kredensial Wi-Fi dan MQTT tetap aman.
- File model alternatif untuk skenario pengujian kedua tersedia di `week9/hasil/s2/model_centroid.json`.