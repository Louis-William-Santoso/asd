# EdgeScope — UAS ASD
Dashboard tambahan untuk project asli. Seluruh file asli dipertahankan.

## Demo di Windows PowerShell
Ekstrak ZIP, buka folder hasil ekstrak di VS Code, lalu terminal pada folder yang berisi `week9` dan `web`.
```
python web/server.py
```
Buka http://localhost:8000 di browser. Ctrl+C untuk berhenti. Python 3.10+; mode demo tidak membutuhkan pip/internet. Demo replay dataset sintetis asli (35 sampel awal preload, kemudian 1 sampel/detik), bukan data ESP32 langsung.

## MQTT lab
```powershell
python -m pip install -r web/requirements.txt
$env:MQTT_HOST = "IP_BROKER_LAB"
$env:MQTT_USER = "USERNAME_LAB"
$env:MQTT_PASS = "PASSWORD_LAB"
python web/server.py --mode mqtt
```
Ganti placeholder. Port MQTT default 1883 (`--mqtt-port`), topic `asd/p09/+/telemetry` (`--topic`). Server hanya bind localhost. Gunakan jaringan lab yang diizinkan. Kredensial tidak disimpan ke frontend. Hapus variabel password setelah selesai: `Remove-Item Env:MQTT_PASS`. Tidak ada fallback demo otomatis.

Backend memakai fungsi classify dan rule_baseline asli pada infer_mqtt.py. Firmware asli mengirim data sintetis, bukan sensor fisik. Manifest Kubernetes hanya konfigurasi; agent ONNX belum diintegrasikan karena kode/image tidak tersedia.

## Fitur dan batasan
Enam halaman: Overview, Live monitoring, Event history, Devices, Model performance, Infrastructure. Empat grafik, klasifikasi/baseline, margin centroid (bukan probabilitas), filter perangkat dan kelas, pemilihan jendela sampel, pause/resume, export CSV. Histori dan latensi maksimal 600 pesan tersimpan di RAM; restart menghapus histori. Counter total berlaku selama sesi. Pause hanya tampilan. Export mengikuti filter perangkat dan filter kelas pada Event history. P50/P95 hanya parse + inferensi lokal, bukan end-to-end. Online = pesan dalam lima detik terakhir. Sequence gap hanya indikasi. Akurasi memakai model asli dan split dataset yang sama dengan script training, bukan validasi kebakaran nyata.

## Pengujian
`python -m unittest discover -s web -p "test_*.py"`
MQTT memerlukan pengujian dengan broker dan perangkat lab.
