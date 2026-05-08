# Smart Parking System with Computer Vision (OCR) & RFID Verification

Proyek ini adalah sistem parkir pintar yang menerapkan **Two-Factor Authentication (2FA)** untuk keamanan ganda. Sistem ini memvalidasi akses kendaraan berdasarkan dua parameter:
1.  **Fisik:** Kartu RFID yang terdaftar.
2.  **Visual:** Plat nomor kendaraan yang terdeteksi oleh kamera (OCR) harus sesuai dengan pemilik kartu.

Sistem ini dibangun menggunakan **ESP32-CAM** untuk video streaming, **NodeMCU ESP8266** untuk kontrol hardware (RFID/Indikator), dan **Python** sebagai server pemrosesan utama.

---

## 📋 Fitur Utama
* **Real-time License Plate Detection:** Menggunakan OpenCV dan EasyOCR untuk membaca plat nomor dari video stream.
* **RFID Integration:** Pembacaan kartu ID menggunakan modul RC522.
* **Double Verification Logic:** Gerbang hanya terbuka jika UID Kartu terdaftar **DAN** Plat Nomor yang terdeteksi kamera cocok dengan database.
* **Feedback System:** Indikator LED dan Buzzer untuk status "Diterima" (Akses Buka) atau "Ditolak".
* **Auto-Reset Buffer:** Sistem otomatis menghapus data plat nomor lama jika tidak ada kendaraan selama 5 detik.

---

## 🛠️ Kebutuhan Hardware

### 1. Mikrokontroler
* **ESP32-CAM** (Sebagai IP Camera).
* **NodeMCU ESP8266** (Sebagai Controller RFID & Output).

### 2. Sensor & Aktuator
* **RFID RC522** (Reader Kartu).
* **Buzzer** (Indikator Suara).
* **LED** (Indikator Visual pengganti gerbang/servo).
* **Kabel Jumper & Breadboard**.

---

## 🔌 Skema Pengkabelan (Wiring)

### A. NodeMCU ESP8266 ke RFID RC522
| Pin RC522 | Pin NodeMCU | GPIO |
| :--- | :--- | :--- |
| SDA (SS) | D4 | GPIO 2 |
| SCK | D5 | GPIO 14 |
| MOSI | D7 | GPIO 13 |
| MISO | D6 | GPIO 12 |
| GND | GND | - |
| RST | D3 | GPIO 0 |
| 3.3V | 3.3V | - |

### B. NodeMCU ESP8266 ke Indikator (LED & Buzzer)
| Komponen | Pin NodeMCU | Keterangan |
| :--- | :--- | :--- |
| **LED (+)Positif** | **D1** | Indikator Sukses |
| **Buzzer (+)Positif** | **D2** | Indikator Suara |
| **GND Komponen** | **GND** | Ground |

---

## 💻 Instalasi Software

### 1. Persiapan Environment Python
Disarankan menggunakan **Python 3.10** untuk kompatibilitas library AI terbaik.

```bash
# 1. Buat Virtual Environment (di folder proyek)
py -3.10 -m venv venv

# 2. Aktifkan Virtual Environment
# Windows:
.\venv\Scripts\Activate

# 3. Install Library yang dibutuhkan
pip install opencv-python imutils easyocr pyserial numpy
```

### 2. Upload Program Arduino

* **ESP32-CAM:** Buka *Examples > ESP32 > Camera > CameraWebServer*. Upload ke board ESP32-CAM.
* **NodeMCU:** Upload file `Esp8266RfidBuzzerLedConf.ino` (kode yang menangani RFID, LED, dan Buzzer).

---

## ⚙️ Konfigurasi Sistem

Sebelum menjalankan program, buka file `main_sistem.py` dan sesuaikan konfigurasi berikut:

```python
# 1. Masukkan IP Address yang didapat dari Serial Monitor ESP32-CAM
URL_KAMERA = "http://192.168.X.XXX:81/stream" 

# 2. Masukkan Port USB dimana NodeMCU tercolok (Cek Device Manager)
PORT_SERIAL = "COM3" 

# 3. Daftarkan User, UID Kartu, dan Plat Nomor
DATABASE_USER = {
    "UID_KARTU_1": "PLATNOMOR1",
    "UID_KARTU_2": "PLATNOMOR2"
}
```

---

## 🚀 Cara Menjalankan

1. Hubungkan **ESP32-CAM** ke sumber daya (bisa via USB laptop/Powerbank). Pastikan satu jaringan WiFi dengan Laptop.
2. Hubungkan **NodeMCU** ke Laptop via USB.
3. Pastikan **Serial Monitor Arduino IDE tertutup** (agar port tidak terkunci).
4. Jalankan perintah berikut di terminal VS Code / PowerShell:

```bash
python main_sistem.py
```

5. Arahkan kamera ke Plat Nomor kendaraan.
6. Tempelkan Kartu RFID ke reader.
7. Lihat hasil di layar laptop dan respon LED/Buzzer.

---

## 🧩 Alur Logika Program

1. **Kamera** mendeteksi dan membaca teks plat nomor secara terus menerus (*Real-time*).
2. Teks plat nomor disimpan dalam memori sementara (*buffer*).
3. Saat pengguna menempelkan **Kartu RFID**:
   * NodeMCU mengirim UID Kartu ke Python.
   * Python mengecek: *"Apakah UID terdaftar?"* **DAN** *"Apakah Plat Nomor di memori sesuai dengan pemilik UID?"*

4. **Jika Cocok:** Python mengirim sinyal "BUKA" -> NodeMCU menyalakan LED & Bunyi Buzzer "Ding-Dong".
5. **Jika Tidak Cocok:** Python mengirim sinyal "TOLAK" -> NodeMCU mematikan LED & Bunyi Buzzer Alarm.

---

## ⚠️ Troubleshooting

* **Error `Access is denied` pada COM Port:**
  * Tutup Serial Monitor di Arduino IDE, karena port sedang dipakai di sana. Cabut-colok USB NodeMCU.

* **Kamera Error / Tidak Muncul:**
  * Pastikan laptop dan ESP32-CAM terhubung ke WiFi yang sama.
  * Cek IP Address apakah berubah (Reset ESP32-CAM untuk melihat IP baru).

* **Plat Nomor Tidak Terbaca:**
  * Pastikan pencahayaan cukup terang.
  * Pastikan posisi kamera sejajar dengan plat nomor (tidak terlalu miring).

---

## 📁 Struktur Proyek

```
MikirParkirFeature2/
├── main_sistem.py                      # Program utama Python
├── CameraWebServer/                    # Kode ESP32-CAM
│   └── CameraWebServer.ino
├── Esp8266RfidBuzzerLedConf/          # Kode NodeMCU ESP8266
│   └── Esp8266RfidBuzzerLedConf.ino
└── README.md                           # Dokumentasi proyek
```

---

**Author:** Mahasiswa Teknik Informatika (EAS Pengolahan Citra Digital)
