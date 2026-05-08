# 📋 Instruksi Penggunaan

## 📥 Persiapan

1. **Download** folder dari Google Drive
2. **Extract**
3. **Download Dataset (Opsional)** dari:
   - GitHub: https://github.com/WeirdoKitten/pcd-parking-detection
   - Kaggle: https://www.kaggle.com/datasets/trainingdatapro/parking-space-detection-dataset

## 🚀 Cara Menjalankan (Paling Mudah)

### Langkah 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Langkah 2: Jalankan Web UI
```bash
python app.py
```

### Langkah 3: Buka Browser
Otomatis terbuka di: `http://localhost:7861`

### Langkah 4: Upload Gambar & Test
- Upload gambar parkiran
- Klik "Deteksi Slot Parkir"
- Lihat hasil!

## 📊 File Penting

- **Model**: `model/best.pt` (model final yang sudah trained)
- **Sample**: `sample_images/` (gambar untuk test)
- **Source**: `app.py` (web UI), `detect_parking.py` (alternatif CLI)

## 🔄 Jika Ingin Retrain Model

1. Download dataset lengkap
2. Jalankan: `python train_model.py`
3. Model baru disimpan di: `runs/parking_detection/`

## ❓ Troubleshooting

**Error: No module named 'ultralytics'**
```bash
pip install ultralytics opencv-python pillow gradio
```

**Port already in use:**
Edit `app.py`, ganti `server_port=7861` ke port lain (misal 7862)