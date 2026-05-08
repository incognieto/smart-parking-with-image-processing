# 🅿️ Smart Parking System with Image Processing

A comprehensive smart parking solution developed as a final project for the **Digital Image Processing (Pengolahan Citra Digital)** course. This system leverages computer vision and IoT hardware to deliver an intelligent, automated parking management experience through two distinct but complementary features.

---

## 👥 Team Members

This project was developed collaboratively by:

| Name | Student ID |
|---|---|
| **Farras Ahmad Rasyid** | 231524006 |
| **Nieto Salim Maula** | 231524019 |
| **Satria Permata Sejati** | 231524026 |

> All members contributed equally to every aspect of the project. There was no specific division of labor — all features, design decisions, and debugging were handled as a fully collaborative team effort.

---

## 📖 Project Overview

This repository contains two integrated features that together form a complete smart parking ecosystem:

| Feature | Description |
|---|---|
| **Feature 1 — Parking Space Detection** | AI-powered detection of free/occupied parking slots from overhead images using a trained YOLOv8 model, accessible via a Gradio web UI. |
| **Feature 2 — Gate Access Control (RFID + OCR)** | A real-time two-factor authentication (2FA) system that cross-validates an RFID card against a live camera OCR reading of the vehicle's license plate before opening the parking gate. |

---

## 📁 Repository Structure

```
smart-parking-with-image-processing/
├── MikirParkirFeature1/              # Feature 1: Parking Space Detection (AI)
│   ├── app.py                        # Gradio web UI entry point
│   ├── detect_parking.py             # Core inference/detection logic (ParkingDetector class)
│   ├── train_model.py                # YOLOv8 training script
│   ├── parse_annotations.py          # Dataset annotation parser
│   ├── split_dataset.py              # Train/val/test dataset splitter
│   ├── parking_dataset.yaml          # YOLOv8 dataset configuration
│   ├── model/
│   │   └── best.pt                   # Pre-trained YOLOv8 model weights
│   ├── sample_images/                # Sample parking lot images for testing
│   └── requirements.txt              # Python dependencies
│
└── MikirParkirFeature2/              # Feature 2: Gate Access Control (RFID + OCR)
    ├── main_sistem.py                # Main Python system controller
    ├── CameraWebServer/              # ESP32-CAM Arduino firmware
    │   └── CameraWebServer.ino
    ├── Esp8266RfidBuzzerLedConf/     # NodeMCU ESP8266 Arduino firmware
    │   └── Esp8266RfidBuzzerLedConf.ino
    └── README.md
```

---

## ✨ Feature 1 — Parking Space Detection (AI)

### How It Works

1. A parking lot image is uploaded through a **Gradio web interface**.
2. The image is processed by a **YOLOv8** object detection model that classifies each parking slot into one of three states:
   - 🟢 **Free** — The slot is empty and available.
   - 🔴 **Occupied** — The slot is taken by a vehicle.
   - 🟡 **Partially Free** — The slot is only partially occupied.
3. The result is returned as an annotated image with colored bounding boxes and a real-time statistics summary (total slots, occupancy rate, availability rate).

### Model Performance

| Metric | Score |
|---|---|
| **mAP50** | 98.4% |
| **Precision** | 99.5% |
| **Recall** | 91.9% |

### Tech Stack

- **YOLOv8** (Ultralytics) — Object detection model
- **OpenCV** — Image processing
- **Gradio** — Web UI framework
- **PyTorch** — Deep learning backend

### Quick Start

**1. Install dependencies:**
```bash
cd MikirParkirFeature1
pip install -r requirements.txt
```

**2. Run the web UI:**
```bash
python app.py
```

**3. Open your browser:**
```
http://localhost:7861
```

**4. Upload a parking lot image and click "Deteksi Slot Parkir".**

### (Optional) Retrain the Model

To train the model from scratch using your own dataset:

```bash
# Download the dataset (optional)
# GitHub: https://github.com/WeirdoKitten/pcd-parking-detection
# Kaggle: https://www.kaggle.com/datasets/trainingdatapro/parking-space-detection-dataset

python train_model.py
```

The best model weights will be saved to `runs/parking_detection/yolov8n_parking/weights/best.pt`.

### Troubleshooting

| Problem | Solution |
|---|---|
| `No module named 'ultralytics'` | Run `pip install ultralytics opencv-python pillow gradio` |
| Port already in use | Edit `app.py` and change `server_port=7861` to another port (e.g., `7862`) |
| Model not found | Ensure `model/best.pt` exists, or run `python train_model.py` to train one |

---

## ✨ Feature 2 — Gate Access Control (RFID + OCR)

### How It Works

This feature implements **Two-Factor Authentication (2FA)** for parking gate access:

1. 📹 The **ESP32-CAM** streams live video, and the Python server continuously reads license plates from the stream using **EasyOCR** + **OpenCV** contour detection.
2. 🪪 When a user taps their **RFID card** on the RC522 reader connected to the **NodeMCU ESP8266**, the card UID is sent via serial to the Python controller.
3. 🔐 The Python controller performs a **double verification**:
   - ✅ Is the RFID card UID registered in the database?
   - ✅ Does the camera-detected license plate match the registered plate for that card?
4. If **both checks pass** → Python sends `"BUKA"` → NodeMCU activates LED + Buzzer ("Ding-Dong").
5. If **either check fails** → Python sends `"TOLAK"` → NodeMCU triggers the alarm buzzer.
6. A **5-second auto-reset buffer** clears the detected plate if no vehicle is present, preventing replay attacks.

### System Diagram

```
[ESP32-CAM] ---(WiFi/HTTP Stream)---> [Python Server]
                                            |
[RFID RC522] -> [NodeMCU ESP8266] ---(USB Serial)---> [Python Server]
                                            |
                              +-------------+-------------+
                              |                           |
                         [LED Indicator]          [Buzzer Indicator]
```

### Hardware Requirements

#### Microcontrollers
- **ESP32-CAM** — Acts as an IP camera streaming video over WiFi
- **NodeMCU ESP8266** — Controls RFID reading, LED, and Buzzer

#### Components
- **RFID RC522** — Card reader module
- **LED** — Visual access indicator
- **Buzzer** — Audio access indicator
- Jumper wires & breadboard

### Wiring Guide

**NodeMCU ESP8266 → RFID RC522:**

| RC522 Pin | NodeMCU Pin | GPIO |
|:---|:---|:---|
| SDA (SS) | D4 | GPIO 2 |
| SCK | D5 | GPIO 14 |
| MOSI | D7 | GPIO 13 |
| MISO | D6 | GPIO 12 |
| GND | GND | — |
| RST | D3 | GPIO 0 |
| 3.3V | 3.3V | — |

**NodeMCU ESP8266 → Indicators:**

| Component | NodeMCU Pin | Description |
|:---|:---|:---|
| LED (+) | D1 | Access granted indicator |
| Buzzer (+) | D2 | Audio indicator |
| GND | GND | Common ground |

### Setup & Installation

**1. Python environment setup (Python 3.10 recommended):**
```bash
cd MikirParkirFeature2

# Create and activate a virtual environment
py -3.10 -m venv venv
.\venv\Scripts\Activate   # Windows

# Install required libraries
pip install opencv-python imutils easyocr pyserial numpy
```

**2. Upload Arduino firmware:**
- **ESP32-CAM**: Flash `CameraWebServer.ino` (Arduino IDE → Examples → ESP32 → Camera → CameraWebServer)
- **NodeMCU**: Flash `Esp8266RfidBuzzerLedConf/Esp8266RfidBuzzerLedConf.ino`

**3. Configure `main_sistem.py`:**
```python
# Set the ESP32-CAM IP address (check Serial Monitor after boot)
URL_KAMERA = "http://192.168.X.XXX:81/stream"

# Set the USB port for NodeMCU (check Device Manager)
PORT_SERIAL = "COM3"

# Register users: { "RFID_UID": "LICENSE_PLATE" }
DATABASE_USER = {
    "ABCD1234": "B1234XYZ",
}
```

**4. Run the system:**
```bash
# Ensure Arduino Serial Monitor is CLOSED before running
python main_sistem.py
```

### Troubleshooting

| Problem | Solution |
|---|---|
| `Access is denied` on COM port | Close Arduino IDE Serial Monitor; unplug and replug the NodeMCU |
| Camera stream not opening | Ensure laptop and ESP32-CAM are on the same WiFi network; check for IP changes after reboot |
| License plate not detected | Improve lighting conditions; position camera level with the plate |

---

## 🛠️ Technologies Used

| Category | Technology |
|---|---|
| AI / ML | YOLOv8 (Ultralytics), PyTorch |
| Computer Vision | OpenCV, EasyOCR, imutils |
| Web UI | Gradio |
| IoT Hardware | ESP32-CAM, NodeMCU ESP8266, RFID RC522 |
| Communication | Serial (USB), HTTP (WiFi Stream) |
| Language | Python 3.10+ |

---

## 📜 License

This project was developed for academic purposes as part of the **Digital Image Processing** course at **Politeknik Negeri Bandung**.

© 2026 — Smart Parking with Image Processing Team
