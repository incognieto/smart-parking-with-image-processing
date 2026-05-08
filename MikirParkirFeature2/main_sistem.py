import cv2
import imutils
import numpy as np
import easyocr
import serial
import time

# =============================================================================
# KONFIGURASI PENGGUNA (WAJIB DIISI)
# =============================================================================

# 1. IP Address ESP32-CAM (Cek di Serial Monitor Arduino saat boot ESP32-CAM)
#    Jangan lupa tambahkan ":81/stream" di belakangnya
URL_KAMERA = "http://10.42.0.241:81/stream" 

# 2. Port USB NodeMCU (Cek di Device Manager / Arduino IDE)
#    Contoh Windows: "COM3", "COM4", dll.
PORT_SERIAL = "COM3"
BAUD_RATE   = 9600

# 3. DATABASE PENGGUNA
#    Format: "UID_KARTU" : "PLAT_NOMOR"
#    Pastikan UID huruf besar semua tanpa spasi.
#    Pastikan Plat Nomor huruf besar semua tanpa spasi.
DATABASE_USER = {
    "B969F800": "XX1234ABC",  
    "05811D655BC100": "B1032SSO",
}

# =============================================================================
# INISIALISASI SISTEM
# =============================================================================

print("[INIT] Menghubungkan ke NodeMCU...")
try:
    ser = serial.Serial(PORT_SERIAL, BAUD_RATE, timeout=1)
    time.sleep(2) # Delay agar koneksi stabil
    print(f"[SUCCESS] Terhubung ke {PORT_SERIAL}")
except Exception as e:
    print(f"[ERROR] Gagal koneksi Serial: {e}")
    print("Pastikan NodeMCU tercolok dan PORT_SERIAL benar.")
    exit()

print("[INIT] Memuat Model AI (EasyOCR)...")
reader = easyocr.Reader(['en']) 

# Variabel Global (Buffer Memori)
last_detected_plate = ""  # Menyimpan teks plat terakhir
last_detection_time = 0   # Menyimpan waktu kapan terakhir melihat plat
RESET_TIME = 5.0          # Berapa detik data disimpan sebelum dihapus

def clean_text(text):
    """Membersihkan teks hasil OCR (Hapus spasi & simbol)"""
    return "".join(e for e in text if e.isalnum()).upper()

# =============================================================================
# LOOP UTAMA
# =============================================================================

print(f"[INIT] Membuka kamera: {URL_KAMERA}")
cap = cv2.VideoCapture(URL_KAMERA)

if not cap.isOpened():
    print("[ERROR] Tidak bisa membuka stream video. Cek IP Address!")
    exit()

print(">>> SISTEM PARKIR PINTAR SIAP <<<")

while True:
    # --- 1. PROSES VIDEO (MATA) ---
    ret, frame = cap.read()
    if not ret:
        print("[WARNING] Frame error / Kamera disconnect")
        break

    # Pre-processing gambar
    frame = imutils.resize(frame, width=620)
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    
    # Filter noise & Deteksi Tepi
    gray = cv2.bilateralFilter(gray, 11, 17, 17)
    edged = cv2.Canny(gray, 30, 200)

    # Cari Kontur (Bentuk)
    keypoints = cv2.findContours(edged.copy(), cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
    contours = imutils.grab_contours(keypoints)
    contours = sorted(contours, key=cv2.contourArea, reverse=True)[:10]

    location = None
    for contour in contours:
        approx = cv2.approxPolyDP(contour, 10, True)
        # Jika punya 4 sudut, kemungkinan plat nomor
        if len(approx) == 4:
            location = approx
            break

    # Jika kotak plat ditemukan
    if location is not None:
        mask = np.zeros(gray.shape, np.uint8)
        new_image = cv2.drawContours(mask, [location], 0, 255, -1)
        new_image = cv2.bitwise_and(frame, frame, mask=mask)

        (x, y) = np.where(mask == 255)
        (topx, topy) = (np.min(x), np.min(y))
        (bottomx, bottomy) = (np.max(x), np.max(y))
        cropped = gray[topx:bottomx+1, topy:bottomy+1]

        # Baca Teks dengan AI
        try:
            result = reader.readtext(cropped)
            if result:
                raw_text = result[0][-2]
                accuracy = result[0][-1]

                # Filter akurasi (minimal 40% yakin)
                if accuracy > 0.4:
                    cleaned = clean_text(raw_text)
                    
                    # Cek panjang karakter agar masuk akal (Plat min 3 huruf)
                    if len(cleaned) > 3:
                        # UPDATE BUFFER
                        last_detected_plate = cleaned
                        last_detection_time = time.time() # Reset waktu kadaluarsa

                        # Gambar Kotak Hijau
                        cv2.drawContours(frame, [location], -1, (0, 255, 0), 2)
                        cv2.putText(frame, f"{cleaned}", (location[0][0][0], location[0][0][1] - 10), 
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
        except:
            pass

    # --- 2. LOGIKA RESET (PEMBERSIHAN DATA LAMA) ---
    # Jika sudah 5 detik tidak melihat plat, anggap mobil sudah pergi
    if (time.time() - last_detection_time) > RESET_TIME and last_detected_plate != "":
        print(f"[INFO] Reset data. Plat {last_detected_plate} kadaluarsa.")
        last_detected_plate = ""
    
    # Tampilkan Status di Layar
    if last_detected_plate:
        status_text = f"TERDETEKSI: {last_detected_plate}"
        color = (0, 255, 255) # Kuning
    else:
        status_text = "MENUNGGU KENDARAAN..."
        color = (0, 0, 255)   # Merah

    cv2.rectangle(frame, (0, 0), (300, 40), (0,0,0), -1)
    cv2.putText(frame, status_text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

    # --- 3. PROSES SERIAL (RFID / INTERAKSI) ---
    if ser.in_waiting > 0:
        try:
            line = ser.readline().decode('utf-8').strip()
            
            # Jika NodeMCU mengirim data UID
            if line.startswith("UID:"):
                rfid_uid = line.split(":")[1]
                print(f"\n[SCAN] Kartu Masuk: {rfid_uid}")
                
                # Cek 1: Apakah kamera melihat plat?
                if last_detected_plate == "":
                    print(">>> DITOLAK: Tidak ada kendaraan di depan kamera!")
                    ser.write(b"TOLAK\n")
                
                # Cek 2: Apakah kartu terdaftar di Database?
                elif rfid_uid in DATABASE_USER:
                    registered_plate = DATABASE_USER[rfid_uid]
                    
                    print(f"      Pemilik Kartu: {registered_plate}")
                    print(f"      Kendaraan Asli: {last_detected_plate}")

                    # Cek 3: Apakah Plat Nomor Cocok?
                    # Kita pakai 'in' untuk toleransi kesalahan baca sedikit
                    # (Misal: DB='B1234XY', Kamera='B1234XYZ' -> Masih dianggap True)
                    if registered_plate in last_detected_plate or last_detected_plate in registered_plate:
                        print(">>> AKSES DITERIMA: Gerbang Dibuka!")
                        ser.write(b"BUKA\n")
                        # Reset plat setelah gerbang buka agar tidak bisa tap 2x
                        last_detected_plate = "" 
                    else:
                        print(">>> DITOLAK: Plat Nomor Tidak Sesuai!")
                        ser.write(b"TOLAK\n")
                
                else:
                    print(">>> DITOLAK: Kartu Tidak Terdaftar!")
                    ser.write(b"TOLAK\n")

        except Exception as e:
            print(f"[ERROR Serial] {e}")

    # Tampilkan Jendela Video
    cv2.imshow("Sistem Parkir - Final", frame)

    # Tekan 'q' untuk keluar
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
ser.close()
print("Sistem Dimatikan.")