# -*- coding: utf-8 -*-
"""Revisi 2 modul praktikum P09: inventaris terkonfirmasi 6 Raspberry Pi + 10 ESP32-C3, 150 menit.
File draf pertama tidak ditimpa; output adalah dokumen baru.
"""
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from pathlib import Path

OUT = Path(r"D:\ai-workspace\administrasi dosen\ASD\P09-praktikum\Modul Praktikum P09 Edge AI - Raspberry Pi dan ESP32-C3 (Revisi 3 - 4 stasiun).docx")
NAVY="17324D"; TEAL="008C95"; PALE="EAF3F7"; PALEGREEN="E4F2EC"; PALEYELLOW="FFF3D9"; PALEPINK="F8E8E6"; GREY="5E6B75"; WHITE="FFFFFF"

doc=Document()
sec=doc.sections[0]
sec.top_margin=Cm(1.8); sec.bottom_margin=Cm(1.7); sec.left_margin=Cm(2.0); sec.right_margin=Cm(2.0)
styles=doc.styles
normal=styles["Normal"]
normal.font.name="Calibri"; normal.font.size=Pt(10)
normal.element.rPr.rFonts.set(qn("w:eastAsia"),"Calibri")
normal.paragraph_format.space_after=Pt(4); normal.paragraph_format.line_spacing=1.08
for name, size, col in [("Heading 1",16,NAVY),("Heading 2",12,TEAL),("Heading 3",10.5,NAVY)]:
    st=styles[name]; st.font.name="Calibri"; st.font.size=Pt(size); st.font.bold=True; st.font.color.rgb=RGBColor.from_string(col)
    st.element.rPr.rFonts.set(qn("w:eastAsia"),"Calibri")
    st.paragraph_format.space_before=Pt(10); st.paragraph_format.space_after=Pt(4)

header=sec.header.paragraphs[0]
header.text="1604D474  |  AUTONOMOUS SYSTEMS DEPLOYMENT  |  P09 EDGE AI  |  REVISI 3"
header.alignment=WD_ALIGN_PARAGRAPH.RIGHT
for r in header.runs: r.font.name="Calibri"; r.font.size=Pt(8); r.font.color.rgb=RGBColor.from_string(GREY)
footer=sec.footer.paragraphs[0]
footer.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=footer.add_run("Revisi 3 (4 Raspberry Pi, 10 ESP32-C3) - sel hasil sengaja kosong sampai perangkat diuji aktual")
r.font.name="Calibri"; r.font.size=Pt(8); r.font.color.rgb=RGBColor.from_string(GREY)

def shade(cell, fill):
    tcPr=cell._tc.get_or_add_tcPr(); shd=OxmlElement("w:shd"); shd.set(qn("w:fill"),fill); tcPr.append(shd)

def set_cell(cell, text, bold=False, color=None, size=9):
    cell.text=""
    q=cell.paragraphs[0]; q.paragraph_format.space_after=Pt(1)
    rr=q.add_run(str(text)); rr.bold=bold; rr.font.name="Calibri"; rr.font.size=Pt(size)
    if color: rr.font.color.rgb=RGBColor.from_string(color)
    cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER

def table(headers, rows, widths=None, size=8.8):
    t=doc.add_table(rows=1, cols=len(headers)); t.style="Table Grid"; t.alignment=WD_TABLE_ALIGNMENT.CENTER
    for i,h in enumerate(headers):
        set_cell(t.rows[0].cells[i],h,True,WHITE,size); shade(t.rows[0].cells[i],NAVY)
    for ri,row in enumerate(rows):
        cells=t.add_row().cells
        for i,v in enumerate(row):
            set_cell(cells[i],v,False,None,size)
            if ri%2==1: shade(cells[i],"F6F8FA")
    for row in t.rows:
        trpr=row._tr.get_or_add_trPr(); cant=OxmlElement("w:cantSplit"); trpr.append(cant)
    hdr=OxmlElement("w:tblHeader"); hdr.set(qn("w:val"),"true"); t.rows[0]._tr.get_or_add_trPr().append(hdr)
    for cell in t.rows[0].cells:
        for q in cell.paragraphs: q.paragraph_format.keep_with_next=True
    if widths:
        for row in t.rows:
            for i,w in enumerate(widths): row.cells[i].width=Cm(w)
    doc.add_paragraph().paragraph_format.space_after=Pt(1)
    return t

def p(text="", bold=False, italic=False, color=None, size=None, align=None):
    para=doc.add_paragraph()
    if align is not None: para.alignment=align
    rr=para.add_run(text); rr.bold=bold; rr.italic=italic
    if size: rr.font.size=Pt(size)
    if color: rr.font.color.rgb=RGBColor.from_string(color)
    return para

def bullet(text, level=0):
    para=doc.add_paragraph(style="List Bullet" if level==0 else "List Bullet 2")
    para.paragraph_format.space_after=Pt(2); para.add_run(text)
    return para

def numbered(text, number):
    para=doc.add_paragraph(); para.paragraph_format.left_indent=Cm(.45); para.paragraph_format.first_line_indent=Cm(-.4)
    para.paragraph_format.space_after=Pt(3)
    rr=para.add_run(str(number)+". "); rr.bold=True
    para.add_run(text)
    return para

def code(text):
    para=doc.add_paragraph(); para.paragraph_format.left_indent=Cm(.25); para.paragraph_format.right_indent=Cm(.25)
    para.paragraph_format.space_before=Pt(2); para.paragraph_format.space_after=Pt(5)
    ppr=para._p.get_or_add_pPr(); shd=OxmlElement("w:shd"); shd.set(qn("w:fill"),"F1F4F7"); ppr.append(shd)
    rr=para.add_run(text); rr.font.name="Consolas"; rr.font.size=Pt(8.5); rr.font.color.rgb=RGBColor.from_string("263238")
    rr._element.rPr.rFonts.set(qn("w:eastAsia"),"Consolas")
    return para

def callout(label,text,fill=PALEYELLOW):
    t=doc.add_table(rows=1,cols=1); t.style="Table Grid"; cell=t.cell(0,0); shade(cell,fill); cell.text=""
    trpr=t.rows[0]._tr.get_or_add_trPr(); cant=OxmlElement("w:cantSplit"); trpr.append(cant)
    q=cell.paragraphs[0]; q.paragraph_format.space_after=Pt(2)
    a=q.add_run(label+" "); a.bold=True; a.font.color.rgb=RGBColor.from_string(NAVY)
    b=q.add_run(text); b.font.size=Pt(9.5)
    doc.add_paragraph().paragraph_format.space_after=Pt(1)

# ============================ COVER ============================
p("MATA KULIAH 1604D474",True,False,TEAL,10)
para=doc.add_paragraph(); para.paragraph_format.space_before=Pt(24); para.paragraph_format.space_after=Pt(6)
r=para.add_run("MODUL PRAKTIKUM P09 - REVISI 3\nEDGE AI PADA PERANGKAT EDGE\nEMPAT STASIUN RASPBERRY PI + ESP32-C3")
r.bold=True; r.font.name="Calibri"; r.font.size=Pt(23); r.font.color.rgb=RGBColor.from_string(NAVY)
p("Telemetry ESP32-C3 -> broker dan inferensi lokal pada Raspberry Pi tiap stasiun",False,False,GREY,15)
p("Durasi: 150 menit  |  Mode: luring, 4 stasiun mandiri  |  Status: draf operasional - sel hasil kosong sampai pengujian perangkat aktual",True,False,NAVY,11)
doc.add_paragraph()
table(["Item inventaris (terkonfirmasi)", "Detail", "Status verifikasi ulang"], [
 ["4 Raspberry Pi","1 unit per stasiun (S1-S4): gateway, broker MQTT, dan inferensi lokal stasiun itu sendiri.","Model, OS, arsitektur, catu daya, microSD: BELUM dikonfirmasi - lihat tabel item verifikasi."],
 ["10 ESP32-C3","S1-S2 masing-masing 2 papan; S3-S4 masing-masing 3 papan (uji bertahap 1-, 2-, dan 3-publisher).","Varian board, chip USB, kabel data: BELUM dikonfirmasi."],
 ["Jaringan lab","AP/Wi-Fi khusus praktikum; satu-satunya infrastruktur bersama antar stasiun.","SSID, 2.4 GHz, client isolation, kebijakan firewall: BELUM dikonfirmasi."]], [4.6,7.2,4.2],8.4)
callout("Keputusan pengguna yang dipakai:","sesi 150 menit; lab terkonfirmasi memiliki 4 unit Raspberry Pi dan 10 papan ESP32-C3.",PALEGREEN)
callout("Perbedaan Revisi 2 dari draf pertama:","Stasiun berkurang menjadi 4: S1-S2 memakai 2 papan, S3-S4 memakai 3 papan; eksperimen bertahap 1-, 2-, dan 3-publisher per stasiun; broker dan inferensi tetap mandiri per stasiun sehingga tidak bergantung service stasiun lain; jadwal 150 menit dipertahankan dengan syarat persiapan pra-kelas; sel hasil tetap kosong sampai perangkat benar-benar diuji.",PALE)
p("Penyusun materi ASD - 21 Oktober 2026. File draf pertama tetap tersedia; gunakan Revisi 2 untuk operasional kelas.",False,True,GREY,9,WD_ALIGN_PARAGRAPH.RIGHT)
doc.add_page_break()

# ============================ 1 KONSEP ============================
h=doc.add_heading("1. Konsep stasiun mandiri",level=1)
p("Setiap stasiun adalah replika topologi yang sama: satu Raspberry Pi menjalankan broker Mosquitto dan classifier, dengan 1-3 ESP32-C3 sebagai sumber telemetry. Karena empat stasiun identik, hasil antar stasiun dapat diperbandingkan; node bertambah per stasiun, bukan per kelas.")
table(["Stasiun", "Alat", "Peran dalam eksperimen"], [
 ["S1-S2","1 Raspberry Pi + 2 ESP32-C3 (DEVICE_ID s<N>-a, s<N>-b)","Uji bertahap 1-publisher lalu 2-publisher; menyumbang titik data 1- dan 2-publisher."],
 ["S3-S4","1 Raspberry Pi + 3 ESP32-C3 (DEVICE_ID s<N>-a, s<N>-b, s<N>-c)","Uji bertahap 1-, 2-, dan 3-publisher; satu-satunya titik data 3-publisher."],
 ["Seluruh kelas","4 Pi berdiri sendiri; AP Wi-Fi praktikum sebagai satu-satunya infrastruktur bersama","Instruktur menghimpun tabel 4 baris untuk analisis lintas stasiun."]], [2.5,6.0,7.5],8.4)
p("Kemandirian service: broker dan inferensi milik stasiun itu sendiri, sehingga bila satu Pi bermasalah hanya stasiun itu yang berhenti. Jangan memakai broker atau user MQTT stasiun lain kecuali dosen memerintahkan khusus untuk demo kelas.",False,False,None,9.5)

# ============================ 2 TUJUAN ============================
h=doc.add_heading("2. Tujuan dan kaitan CPMK",level=1)
table(["CPMK / Sub-CPMK RPS", "Bukti belajar di praktikum"], [
 ["CPMK-1: menguraikan arsitektur IoT dan pemrosesan data lokal / Edge AI termasuk protokol edge.","Mahasiswa menjalankan jalur ESP32-C3 - MQTT - Pi - model pada stasiunnya sendiri dan menunjukkan prediksi dihasilkan lokal."],
 ["CPMK-2: merancang algoritma komputasi paralel dan pemrosesan Edge AI untuk kendali spasial.","Mahasiswa membandingkan baseline aturan vs model dan membaca efek penambahan publisher pada broker lokal. Paralelisme penuh ditunda ke M10."],
 ["CPMK-3: mendesain dan mengeksekusi deployment agen pada SBC atau simulator.","Broker dan program inferensi hidup di Raspberry Pi stasiun; board ESP32-C3 mem-publish ID unik."],
 ["CPMK-4: mengevaluasi kinerja, dokumentasi saintifik, dan rekomendasi.","Laporan memuat held-out accuracy, confusion matrix, jumlah pesan/sequence gap, latensi penerima p50/p95, uji stop/start broker, dan rekomendasi."]], [7.3,8.7],8.4)

# ============================ 3 DASAR TEORI ============================
h=doc.add_heading("3. Dasar teori ringkas",level=1)
for x in [
 "Edge AI pada praktik ini: inferensi berjalan di Raspberry Pi jaringan lokal stasiun. ESP32-C3 mengirim fitur; Pi menjalankan model dan menghasilkan label prediksi.",
 "MQTT publish/subscribe; topik per board: `asd/p09/<DEVICE_ID>/telemetry`. Broker tiap stasiun terpisah sehingga domain topik juga terpisah; DEVICE_ID tetap unik lintas kelas agar log gabungan tidak rancu.",
 "Nearest centroid: data training dinormalisasi per fitur; tiap kelas direpresentasikan centroid; input diberi label centroid terdekat. Ini model latihan, bukan sistem produksi, dan bukan jaminan generalisasi.",
 "Data seluruhnya sintetis: CSV generator dan firmware. Kanal bernama temperatur, kelembapan, vibrasi, dan suara tidak dibaca dari sensor fisik.",
 "Latensi skrip Pi (`receiver_parse_to_prediction_ms`) hanya mengukur dari payload diterima sampai prediksi selesai. End-to-end (sensor - Wi-Fi - broker - inferensi - laporan) TIDAK diukur skrip dan tidak boleh dilaporkan memakai angka ini." ]: bullet(x)
callout("Mengapa data sintetis?","Inventaris lab tidak menyebut sensor lingkungan; generator firmware membuat tiga pola kelas buatan (normal/watch/alert) sehingga arsitektur streaming + inferensi tetap dapat diuji secara jujur.",PALE)

# ============================ 4 STASIUN & JADWAL ============================
h=doc.add_heading("4. Pembagian perangkat dan jadwal 150 menit",level=1)
H=doc.add_heading("Peta perangkat per stasiun",level=2)
table(["Stasiun","Raspberry Pi","ESP32-C3","DEVICE_ID","Catatan tugas"], [
 ["S1","1 unit","2 papan","s1-a, s1-b","Uji bertahap 1- dan 2-publisher"],
 ["S2","1 unit","2 papan","s2-a, s2-b","Uji bertahap 1- dan 2-publisher"],
 ["S3","1 unit","3 papan","s3-a, s3-b, s3-c","Uji bertahap 1-, 2-, dan 3-publisher"],
 ["S4","1 unit","3 papan","s4-a, s4-b, s4-c","Uji bertahap 1-, 2-, dan 3-publisher"]],
 [2.0,2.6,2.4,3.6,5.4],8.4)
p("Distribusi tepat: 4 Pi dan 10 board (2+2+3+3). Tidak ada papan cadangan; bila papan di stasiun lain gagal, pinjam satu papan dari stasiun 3-papan (S3 atau S4) sehingga stasiun tersebut tetap minimal 2-publisher, lalu catat peminjaman di laporan.",False,False,None,9.5)
H=doc.add_heading("Jadwal 150 menit (per stasiun)",level=2)
table(["Menit","Kegiatan","Luaran / verifikasi mandiri"], [
 ["0-10","Briefing tujuan, keselamatan jaringan, pembagian stasiun dan papan.","S1-S4 terbagi; ID board dipastikan; password tidak dibagikan lewat lisan/whiteboard terbuka."],
 ["10-30","Eksperimen A: cek Pi, verifikasi broker, uji loopback pub/sub lokal.","IP/OS/arch tercatat; service active; pesan loopback tampil."],
 ["30-50","Eksperimen B: latih model centroid per stasiun.","model_centroid.json; held-out accuracy + confusion matrix tercetak dan dicatat."],
 ["50-75","Eksperimen C: isi secrets.h, kompilasi, flash papan pertama (s<N>-a).","Serial menunjukkan publish=ok dan seq bertambah."],
 ["75-95","Eksperimen D: inferensi lokal dengan 1 publisher.","Prediksi, baseline, latensi per baris muncul; p50/p95 terekam setelah Ctrl+C."],
 ["95-115","Eksperimen E: tambah papan kedua (semua stasiun), lalu papan ketiga (S3-S4).","Dua/tiga DEVICE_ID muncul bersamaan di broker stasiun; pesan per device terhitung."],
 ["115-130","Eksperimen F: pengukuran terjadwal + pengisian tabel kelas.","Tabel 4 baris terisi dengan angka hasil jalan di stasiun."],
 ["130-140","Eksperimen G: stop/start broker stasiun sendiri (dengan izin dosen).","Waktu pulih dan seq gap terekam; berlaku skip dengan alasan."],
 ["140-150","Eksperimen H: cleanup, laporan, rotasi kredensial.","Password tidak tertulis di jurnal; bukti terkumpul; papan dimatikan."]], [1.9,7.0,7.1],8.3)
callout("Kelayakan durasi 150 menit","150 menit realistis dengan syarat persiapan pra-kelas (instalasi broker, arduino core, library PubSubClient sudah selesai). Bila belum, alokasikan +25-40 menit untuk instalasi di Eksperimen A dan potong/fleks-kan eksperimen G. Bila AP Wi-Fi putus, seluruh kelas berhenti bersamaan karena itu satu-satunya infrastruktur eksternal bersama - minta admin lab siap cadangan/jadwal contingency.",PALEPINK)

# ============================ 5 ALAT & VERIFIKASI ============================
h=doc.add_heading("5. Alat, perangkat lunak, dan item verifikasi",level=1)
table(["Item","Status inventaris","Rincian verifikasi sebelum kelas"], [
 ["Raspberry Pi S1-S4","4 unit dikonfirmasi oleh pengguna.","Model tiap unit, `cat /etc/os-release`, `uname -m`, `python3 --version`, `hostname -I`, catu daya, kondisi microSD, label fisik stasiun."],
 ["MQTT broker","Sistem yang dipilih: Mosquitto.","Cek terpasang dan teruji pra-kelas; bila belum, `sudo apt install mosquitto mosquitto-clients` di masing-masing Pi (pra-kelas sangat disarankan)."],
 ["ESP32-C3","10 papan; varian belum dikonfirmasi.","Tulis label silkscreen tiap papan, cek chip bridge USB (native/CH340/CP210x dsb.), board profile Arduino yang cocok, kabel data."],
 ["Arduino toolchain","Belum dikonfirmasi.","Arduino IDE/CLI + Espressif core (versi dicatat) di komputer lab; library PubSubClient terpasang; uji compile atau flash satu papan pra-kelas sebagai smoke test."],
 ["Wi-Fi lab","AP khusus praktikum, satu-satunya service bersama.","SSID 2.4 GHz terisolasi dan berizin; client isolation dinonaktifkan untuk jaringan praktikum dengan izin administrator; reservasi IP/DHCP per Pi bila tersedia."],
 ["Dataset dan skrip","Sudah ada di folder modul.","Salin ke tiap Pi: `sensor_room.csv`, `train_centroid.py`, `infer_mqtt.py`, firmware `.ino`, template `secrets.h`. Jangan menyalin file berisi password."],
 ["Pembagian peran","Belum ditetapkan.","Per stasiun: operator Pi/broker, operator ESP32/serial, pencatat metrik; tukar peran saat eksperimen berganti."]],
 [3.4,4.6,8.0],8.2)
table(["No.","Item yang BELUM dikonfirmasi - cara verifikasi"], [
 ["1","Model eksak tiap Pi + versi OS + arsitektur (`aarch64`/`armv7l`): baca langsung dari terminal tiap Pi; catat di tabel environment laporan."],
 ["2","Varian board ESP32-C3 (baca silkscreen) + chip bridge USB + board profile yang cocok: verifikasi pra-kelas dengan satu papan tiap varian."],
 ["3","Kabel USB data (jumlah/jenis/port) + komputer IDE: pastikan setiap stasiun kebagian kabel data, bukan kabel daya."],
 ["4","SSID praktikum, 2.4 GHz, jumlah klien per AP, izin menonaktifkan client isolation, konfirmasi tanpa forward ke WAN: minta persetujuan administrator lab."],
 ["5","Versi mosquitto, Python, Arduino core, PubSubClient yang benar-benar diperlukan: tulis di laporan bukan di asumsi."],
 ["6","Daftar IP/hostname 4 Pi (reservasi) DHCP atau statik) + label papan: catat di lembar instruktur hari-H."]],
 [1.1,14.9],8.4)

# ============================ 6 PERSIAPAN ============================
h=doc.add_heading("6. Persiapan sebelum kelas (syarat agar 150 menit realistis)",level=1)
for x in [
 "Pra-instalasi di tiap Pi: mosquitto + mosquitto-clients sudah terpasang dan pernah restart sukses. Bila instalasi harus dilakukan saat kelas, jadwal meleset +25-40 menit dan eksperimen G berisiko jadi skip.",
 "Pra-instalasi di komputer lab: Arduino IDE/CLI + Espressif core + library PubSubClient; uji compile minimal satu papan.",
 "Distribusi kredensial per stasiun lewat kanal kelas yang dikelola (tanpa menulis password di lembar yang dibawa-bawa mahasiswa).",
 "Salin folder `P09-praktikum` ke tiap Pi: `sensor_room.csv`, skrip Python, firmware, template secrets. Jangan menyalin `secrets.h` berisi password.",
 "Alokasi papan fisik: tulis nomor stasiun di label papan (s1-a ... s4-c) supaya DEVICE_ID tidak tertukar antar papan dan antar stasiun.",
 "Siapkan ruang kerja masing-masing Pi dan komputer upload; hindari antre di satu workstation saat menyala/flash." ]: bullet(x)
callout("Fallback bila pra-instalasi tidak selesai","(1) Instalasi broker pindah ke awal kelas dan jadwal eksperimen G digeser/dipotong; (2) flash papan kedua (S1-S4) boleh menjadi demo oleh instruktur di satu stasiun; (3) papan ketiga S3/S4 boleh dilewati sehingga semua stasiun tetap menyumbang titik 1- dan 2-publisher; (4) tabel F dinyatakan parsial di laporan bila ada langkah yang tidak teruji.",PALEPINK)

# ============================ 7 PROSEDUR ============================
h=doc.add_heading("7. Prosedur praktikum (per stasiun)",level=1)
p("Notasi `S<N>` dan `p09_s<N>`: ganti `<N>` dengan nomor stasiun 1-4. Setiap eksperimen ditutup dengan daftar verifikasi mandiri; tidak lanjut ke eksperimen berikutnya bila verifikasi belum lolos.",False,False,None,9.5)

H=doc.add_heading("Eksperimen A - identitas Pi dan broker lokal (menit 10-30)",level=2)
p("Semua perintah dijalankan di Terminal Pi stasiun sendiri. Jangan menyalin IP dari contoh/modul lain - ambil dari perangkat langsung.")
code("cat /etc/os-release\nuname -m\npython3 --version\nhostname -I\nsudo systemctl status mosquitto --no-pager")
p("Bila mosquitto belum terpasang (harusnya sudah pra-kelas): `sudo apt install mosquitto mosquitto-clients`, lalu cek status kembali.")
H=doc.add_heading("Konfigurasi broker khusus stasiun",level=3)
code("sudo mosquitto_passwd -c /etc/mosquitto/p09s<NO>.passwd p09_s<NO>\nsudo nano /etc/mosquitto/conf.d/p09-stasiun<NO>.conf")
p("Isi file conf:")
code("listener 1883\nallow_anonymous false\npassword_file /etc/mosquitto/p09s<NO>.passwd")
code("sudo chown mosquitto:mosquitto /etc/mosquitto/p09s<NO>.passwd\nsudo chmod 640 /etc/mosquitto/p09s<NO>.passwd\nsudo systemctl restart mosquitto\nsudo ss -lntp | grep 1883")
p("Verifikasi mandiri A - jangan lanjut ke B sebelum tiga baris ini tercatat:")
code("[A1] IP Pi: ______   OS/arch: ______   python3: ______\n[A2] systemctl: active (running); port 1883 listening\n[A3] loopback pub/sub di 2 terminal Pi:\n  T1: read -s -r MQTT_PASSWORD; printf '\\n'\n      mosquitto_sub -h 127.0.0.1 -u \"p09_s<NO>\" -P \"$MQTT_PASSWORD\" -t 'asd/p09/test/#' -v\n  T2: mosquitto_pub -h 127.0.0.1 -u \"p09_s<NO>\" -P \"$MQTT_PASSWORD\" -t asd/p09/test/ping -m 'ping stasiun <NO>'\n  -> pesan ping tampil di T1 = loopback sukses")
callout("Jangan buka port ke Internet/WAN.","Broker hanya didengar pada jaringan praktikum. Bila board tidak menjangkau Pi, minta administrator memeriksa SSID, client isolation, routing, dan firewall lab - jangan mematikan firewall sendiri atau memindai jaringan kampus.",PALEPINK)

H=doc.add_heading("Eksperimen B - latih model centroid stasiun (menit 30-50)",level=2)
code("mkdir -p hasil/s<NO>\npython3 train_centroid.py --csv sensor_room.csv --out hasil/s<NO>/model_centroid.json")
p("Skrip memakai seed 42, split stratified 75%/25%, normalisasi dari train, lalu laporan held-out accuracy dan confusion matrix.")
p("Verifikasi mandiri B:")
code("[B1] model_centroid.json tersimpan di hasil/s<NO>/\n[B2] held-out accuracy: ______  (dicatat)\n[B3] confusion matrix (ringkas): ______  (dicatat)")
p("Angka B2/B3 khusus split seed 42 data sintetis; tidak mewakili kinerja sensor nyata dan bukan klaim produksi.",False,True,GREY,9)

H=doc.add_heading("Eksperimen C - secrets + flash papan pertama s<N>-a (menit 50-75)",level=2)
numbered("Salin `secrets.example.h` menjadi `secrets.h`. Isi: SSID lab praktikum, `MQTT_HOST` = IP Pi stasiun sendiri (dari A1), `MQTT_USER` = `p09_s<NO>`, password stasiun, `DEVICE_ID` = `s<NO>-a`.",1)
numbered("Di komputer lab: buka `edgeai_esp32c3.ino`, pilih board profile sesuai papan fisik (jangan menebak). Library PubSubClient harus sudah terpasang pra-kelas.",2)
numbered("Kompilasi dan upload lewat kabel data yang cocok; buka serial monitor 115200.",3)
numbered("Serial yang diharapkan (nilai asli bervariasi): `Wi-Fi connected`, `MQTT connected`, `publish=ok`, seq bertambah.",4)
code("# Contoh serial (bagian angka bervariasi):\nWi-Fi connected; IP=<ip subnet lab>\nMQTT connected\nseq=0 publish=ok ...")
callout("Data firmware sintetis","Firmware berputar pada tiga rentang buatan (normal/watch/alert). Label hanya dipakai internal untuk menghasilkan nilai dan tidak dikirim agar tidak jadi ground-truth bocor ke model.",PALE)
p("Verifikasi mandiri C:")
code("[C1] serial: Wi-Fi connected dan publish=ok (catat satu sampel seq ___)\n[C2] di Pi:\n  mosquitto_sub -h 127.0.0.1 -u \"p09_s<NO>\" -P \"$MQTT_PASSWORD\" \\\n    -t 'asd/p09/s<NO>-a/telemetry' -v -C 1   -> payload telemetry pertama tampil")

H=doc.add_heading("Eksperimen D - inferensi lokal 1 publisher (menit 75-95)",level=2)
code("read -r -s MQTT_PASSWORD; printf '\\n'\nmosquitto_sub -h 127.0.0.1 -u \"p09_s<NO>\" -P \"$MQTT_PASSWORD\" \\\n  -t 'asd/p09/+/telemetry' -v | \\\n  python3 -u infer_mqtt.py --model hasil/s<NO>/model_centroid.json | \\\n  tee hasil/s<NO>/log_infer_s<NO>.jsonl")
p("Per baris JSON: topic, device_id, seq, predicted_class, rule_baseline, centroid_margin_not_probability (selisih jarak centroid, BUKAN probabilitas terkalibrasi), dan receiver_parse_to_prediction_ms.")
p("Verifikasi mandiri D:")
code("[D1] device_id s<NO>-a muncul dan seq naik\n[D2] predicted_class terisi: ______ ; rule_baseline: ______\n[D3] setelah Ctrl+C: p50 ___ ms ; p95 ___ ms   (isi bila aliran sudah stabil)")
p("Angka D3 hanya parse+inference di Pi; tidak memasukkan waktu sensor, Wi-Fi, antrean broker, aktuasi, atau cloud.",False,True,GREY,9)

H=doc.add_heading("Eksperimen E - tambah papan kedua dan ketiga (menit 95-115)",level=2)
numbered("Sambungkan papan kedua stasiun (`s<NO>-b`) dan upload dengan secrets yang menyebut DEVICE_ID itu (SSID/host/user tetap milik stasiun sendiri). Semua stasiun melakukannya; bila waktu mepet, papan ketiga boleh menjadi demo instruktur.",1)
numbered("Papan kedua aktif: jalankan pipeline D minimal 120 detik dengan 2 publisher; catat pesan per device dan seq gap per device.",2)
numbered("Stasiun S3-S4 saja: tambahkan papan ketiga (`s<NO>-c`), jalankan ulang window 120 detik dengan 3 publisher, dan catat angkanya sebagai titik 3-publisher.",3)
p("Verifikasi mandiri E:")
code("[E1] device_id s<NO>-a dan s<NO>-b tampil bersama di window yang sama\n[E2] window 2-publisher (120 detik): total pesan: ___ ; seq gap a ___ ; seq gap b ___ ; invalid ___\n[E3] (S3-S4 saja) window 3-publisher: total pesan: ___ ; seq gap a ___ b ___ c ___ ; invalid ___")

H=doc.add_heading("Eksperimen F - tabel kelas dan perbandingan antar stasiun (menit 115-130)",level=2)
p("Setiap stasiun mengisi satu baris tabel kelas dengan angka hasil pengukuran sendiri (bukan angka contoh ini, bukan angka hasil dari komputer lain). Instruktur menghimpun 4 baris untuk analisis lintas stasiun.")
table(["Stasiun","Publisher","Pesan/window","Seq gap/device","Invalid","p50 ms","p95 ms","Pi model + OS","Ket"], [
 ["S1","2","diisi saat praktikum","diisi saat praktikum","diisi saat praktikum","diisi saat praktikum","diisi saat praktikum","diisi saat praktikum","uji 2-publisher"],
 ["S2","2","diisi saat praktikum","diisi saat praktikum","diisi saat praktikum","diisi saat praktikum","diisi saat praktikum","diisi saat praktikum","uji 2-publisher"],
 ["S3","3","diisi saat praktikum","diisi saat praktikum","diisi saat praktikum","diisi saat praktikum","diisi saat praktikum","diisi saat praktikum","uji 3-publisher"],
 ["S4","3","diisi saat praktikum","diisi saat praktikum","diisi saat praktikum","diisi saat praktikum","diisi saat praktikum","diisi saat praktikum","uji 3-publisher"]],
 [4.0,1.6,2.0,2.2,1.3,1.5,1.5,2.4,2.5],8.0)
p("Bandingkan memakai angka sendiri: harapan arah (bukan hasil) adalah p50/p95 dan jumlah pesan per window meningkat ketika publisher bertambah; namun klaim itu baru sah setelah praktikum - modul ini sengaja TIDAK memuat hasil benchmark.",False,True,GREY,9)
p("Verifikasi mandiri F: tabel baris stasiun terisi; baris S3/S4 jelas 3-publisher; kolom p50/p95 memakai satuan ms; tidak ada sel yang diisi angka hasil dari contoh modul.")

H=doc.add_heading("Eksperimen G - uji pemulihan broker stasiun (menit 130-140, dengan izin dosen)",level=2)
numbered("Dengan board tetap publishing, catat seq terakhir tiap device dan waktu stop:",1)
code("[G1] s<NO>-a seq terakhir: ___ ; s<NO>-b seq terakhir: ___ ; s<NO>-c seq terakhir: ___ (bila ada)\n[ G2] sudo systemctl stop mosquitto  ->  mulai stopwatch")
numbered("Amati 10-20 detik pada serial/monitor; tidak ada aktuasi - hanya aliran berhenti.",2)
numbered("`sudo systemctl start mosquitto`; catat waktu sampai `publish=ok` kembali dan aliran prediksi mengalir lagi.",3)
p("Verifikasi mandiri G:")
code("[G3] waktu pulih: ___ detik\n[G4] seq gap per device: s<NO>-a ___ ; s<NO>-b ___ ; s<NO>-c ___ (bila ada)\n[G5] catat serial: aliran publish=ok kembali (waktu ___)")
callout("Hanya stasiun sendiri","Stop/start broker berlaku hanya di Pi stasiun sendiri, bukan di Pi stasiun lain. Bila dosen tidak mengizinkan di Pi tertentu, eksperimen G dinyatakan skipped di laporan dengan alasan.",PALEPINK)

H=doc.add_heading("Eksperimen H - analisis, bukti, cleanup (menit 140-150)",level=2)
numbered("Kumpulkan bukti: file `model_centroid.json`, `hasil/s<NO>/hasil_train.txt` (bila ada), `log_infer_s<NO>.jsonl`, screenshot serial yang tidak memuat password.",1)
numbered("Jawab pertanyaan analisis (bagian 8). Laporan memakai ID stasiun; tanpa password; tanpa IP publik.",2)
numbered("Cleanup: `unset MQTT_USER MQTT_PASSWORD`; `secrets.h` tidak ikut dikumpulkan; papan dimatikan; kabel dikembalikan; entry password p09_s<NO> di file /etc/mosquitto/p09s<NO>.passwd dihapus atau dirotasi oleh dosen di akhir sesi.",3)
numbered("Kembalikan papan sesuai label; bila ada papan yang gagal flash, catat di lembar instruktur sebagai usulan diagnosa/penggantian.",4)

# ============================ 8 HASIL & BUKTI ============================
h=doc.add_heading("8. Hasil yang diharapkan, bukti, dan pertanyaan analisis",level=1)
H=doc.add_heading("Bukti yang dikumpulkan per stasiun",level=2)
for x in [
 "Diagram topologi aktual: 1 Pi + 1-3 board + broker lokal + model lokal per stasiun; tulis model Pi yang benar-benar diuji.",
 "Tabel environment: model Pi, versi OS, arsitektur, python3, versi mosquitto, versi Arduino core, versi PubSubClient - nilai hasil baca terminal, bukan asumsi.",
 "Hasil training (B): split size, held-out accuracy, confusion matrix; dinyatakan dataset sintetis seed 42.",
 "Log infer (jsonl) dan tabel F; pastikan kolom parse-inference dan end-to-end tidak tertukar.",
 "Bukti eksperimen G: urutan stop/start, waktu pulih, seq gap; bila skip, ditulis skipped + alasan.",
 "Rekomendasi minimal 3 poin berdasar hasil ukuran; tandai bagian yang merupakan usulan, bukan hasil ukur.",
 "Kredensial tidak pernah tertulis di bukti atau screenshot; username MQTT boleh tampak di log teknis, tetapi password tidak pernah ada di payload log." ]: bullet(x)
H=doc.add_heading("Pertanyaan analisis",level=2)
for i,x in enumerate([
 "Komponen apa saja yang termasuk di `receiver_parse_to_prediction_ms`? Sebutkan minimal tiga komponen end-to-end yang tidak tercakup, dan bagaimana cara mengukurnya bila diminta.",
 "Bandingkan angka tabel F saat publisher bertambah 1 -> 2 -> 3: apakah p50/p95 dan jumlah pesan per window berubah? Jelaskan dengan angka tiap stasiun; bila tidak berubah, apa kemungkinan penyebabnya dari jendela waktu, model Pi, dan karakter model klasifikasi.",
 "Dari hasil B, apakah model centroid mengungguli rule_baseline pada held-out? Kenapa akurasi stream tanpa label ground truth tidak bisa disebut ground truth akurasi?",
 "Setelah stop/start broker (G), apa perubahan seq gap? Tulis satu usulan desain tetap (misal antrean/replay) yang layak diuji lanjut; tandai jelas sebagai usulan, bukan hasil eksperimen.",
 "Sampaikan batas validitas: seberapa jauh akurasi data sintetis mewakili kinerja mesin/lingkungan nyata? Rancang satu pengujian lanjutan yang dominan memakai data nyata bila pasokan tersedia."],1): numbered(x,i)
H=doc.add_heading("Checklist kompetensi stasiun",level=2)
table(["Komponen","Terpenuhi bila"], [
 ["Topologi","Jalur ESP32-C3 -> broker Pi stasiun sendiri -> inferensi lokal terlihat; semua ID stasiun/board unik."],
 ["Broker mandiri","Broker di Pi stasiun sendiri; tidak memakai broker atau user stasiun lain."],
 ["Inference","Model dilatih dari dataset stasiun; payload tidak membawa label target; perbandingan baseline dilakukan secara setara."],
 ["Evaluasi","Accuracy held-out dan window p50/p95 tercatat dengan satuan milidetik dan window waktu; batas ukur dinyatakan (bukan end-to-end)."],
 ["Resilience","Stop/start broker hanya di stasiun sendiri dengan izin; waktu pulih dan seq gap tercatat."],
 ["Reproducibility & safety","Versi perangkat lunak tertulis; secrets tidak terunggah; data nyata dinyatakan sintetis; end-to-end tidak dipertukarkan dengan parse+inference."]],
 [4.3,11.7],8.6)

# usulan evaluasi
H=doc.add_heading("8.1 Usulan tugas evaluasi (menunggu keputusan dosen)",level=2)
p("Bobot dan rubrik nilai tidak ditetapkan di modul: daftar berikut adalah usulan asisten yang harus dikonfirmasi dosen dan dicek terhadap RPS serta dokumen Project UAS sebelum dipakai untuk penilaian.")
table(["Tugas","Sumber dari materi P09","CPMK utama"], [
 ["Laporan praktikum per stasiun: hasil training (B), tabel beban 1/2/3-publisher dengan p50/p95 dan seq gap (D-F), uji pemulihan broker (G), dan minimal tiga rekomendasi.","Modul praktikum Revisi 3, bagian 7-8","CPMK-3, CPMK-4"],
 ["Latihan keputusan individual: memilih penempatan inferensi edge/cloud/hybrid untuk tiga skenario IoT, dengan dua kriteria penentu dan satu metrik pada tiap skenario.","Slide P09, bagian latihan","CPMK-1, CPMK-2"],
 ["Draft Milestone 1 Project UAS jalur C: perancangan inferensi edge (pilihan model, perangkat, target latensi, fallback, metrik evaluasi) dalam satu halaman.","Slide P09 bagian latihan + dokumen Project UAS","CPMK-2, CPMK-3"]],
 [6.2,6.2,3.6],8.3)
callout("Batas penilaian","Checklist kompetensi stasiun pada bagian 8 adalah alat umpan balik teknis, bukan rubrik nilai. Angka yang belum diukur pada perangkat aktual tidak boleh dipakai sebagai dasar nilai; sertakan batas ukur (parse+inference vs end-to-end) secara jujur saat menganalisis.",PALEPINK)

# ============================ 9 TROUBLESHOOT ============================
h=doc.add_heading("9. Troubleshooting",level=1)
table(["Gejala","Periksa","Tindakan aman"], [
 ["Board tidak muncul di serial","kabel data (bukan kabel daya), port, bridge USB, daya board","Ganti kabel/port; pasangkan board profile sesuai papan fisik, jangan menebak profile."],
 ["Compile PubSubClient tidak ditemukan","library belum terpasang di komputer lab","Pasang pra-kelas; kalau di kelas, gunakan fallback demo dosen atau gunakan laptop lab yang sudah disiapkan."],
 ["MQTT connect gagal (s<N>)","IP Pi stasiun sendiri (bukan IP stasiun lain), service, firewall lab, user/password stasiun","Ambil `hostname -I` ulang; cek status mosquitto; jalankan loopback A; jangan buka port WAN."],
 ["Serial publish=ok tapi prediksi tidak muncul","pipeline D berjalan utuh (mosquitto_sub piped ke infer_mqtt.py), path model, status broker, wildcard topik","Ulangi pipeline D dari terminal baru; cek path hasil/s<NO>/model_centroid.json; baca pesan error di stderr, jangan diabaikan."],
 ["2-publisher: seq tumpang tindih antar device","device_id sama pada dua papan (secrets.h papan kedua belum diubah)","Perbaiki DEVICE_ID -> s<NO>-b; upload kembali; jangan biarkan dua papan memakai ID sama."],
 ["Papan ketiga S3/S4 gagal muncul","secrets.h papan ketiga belum memuat s<NO>-c, kabel/port, board profile","Perbaiki DEVICE_ID menjadi s<NO>-c dan upload ulang; bila tetap gagal, cukup uji 2-publisher dan dinyatakan di laporan."]],
 [3.6,6.0,6.4],8.2)

# ============================ 10 KESELAMATAN ============================
h=doc.add_heading("10. Keselamatan jaringan, kredensial, dan cleanup",level=1)
for x in [
 "Jaringan praktikum harus SSID terisolasi yang diotorisasi administrator lab; tidak ada port-forward ke Internet/WAN; tidak memindai jaringan kampus.",
 "Kredensial per stasiun (p09_s1 ... p09_s4) dipisah agar log dan evaluasi tidak antar-campur; password disediakan/dikelola oleh dosen; tidak pernah ditulis di slide, laporan, shell history, atau repositori.",
 "Bila sesi selesai, dosen/pengelola lab rotasi atau hapus entry per-stasiun dari file password; password yang pernah dipakai di kelas dianggap expired.",
 "`secrets.h` tidak ikut dikumpulkan; jangan unggah log yang masih meninggalkan password dan jangan sertakan nilai password dalam laporan atau screenshot.",
 "Stop/start broker hanya di Pi stasiun sendiri dan dengan izin dosen; broker stasiun lain tidak diutak-atik.",
 "Papan dimatikan setelah uji; tidak ada pengendalian aktuator dalam praktikum ini.",
 "Data seluruhnya sintetis: tidak ada personal data yang masuk sistem." ]: bullet(x)

# ============================ 11 LAMPIRAN ============================
h=doc.add_heading("11. Lampiran: hubungan ke dokumen lain",level=1)
table(["Dokumen","Kaitan"], [
 ["Outline P09 (DRAFT) + slide P09","Konsisten CPMK, jembatan P08, batas data sintetis; slide menutup konsep, modul ini bagian praktik."],
 ["Modul praktikum P08 (MicroK8s)","P08 memakai laptop Docker; P09 berdiri di Pi per stasiun tanpa Docker. Satu hal yang diwariskan adalah p50/p95 dan batas ukur."],
 ["Draf praktikum P09 versi 1 (file lama)","File `.docx` Revisi 2 tetap tersedia; operasional kelas sekarang memakai Revisi 3 (4 Pi + 10 board)."],
 ["Project UAS jalur C","Metrik akurasi/latensi UAS melanjutkan pola pengukuran: p50/p95, confusion matrix, batas ukur eksplisit."]],
 [4.6,11.4],8.6)

doc.save(OUT)
print("OK", OUT)
