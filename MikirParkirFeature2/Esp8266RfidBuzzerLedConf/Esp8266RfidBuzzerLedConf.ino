/*
 * Program: NodeMCU Client (Versi LED & Buzzer)
 * Output: 
 * - Sukses: LED Nyala + Bunyi "Ding-Dong" (Nada Tinggi)
 * - Gagal : LED Mati + Bunyi "Tet-Tet" (Nada Rendah)
 */

#include <SPI.h>
#include <MFRC522.h>

// Definisi Pin
#define SS_PIN     D4
#define RST_PIN    D3
#define LED_PIN    D1  // Ganti Servo jadi LED
#define BUZZER_PIN D2  // Tambahan Buzzer

MFRC522 mfrc522(SS_PIN, RST_PIN);

void setup() {
  Serial.begin(9600);
  SPI.begin();
  mfrc522.PCD_Init();
  
  // Setup Output
  pinMode(LED_PIN, OUTPUT);
  pinMode(BUZZER_PIN, OUTPUT);
  
  // Kondisi Awal: Mati semua
  digitalWrite(LED_PIN, LOW);
  noTone(BUZZER_PIN);
}

void loop() {
  // --- 1. BAGIAN BACA RFID ---
  if (mfrc522.PICC_IsNewCardPresent() && mfrc522.PICC_ReadCardSerial()) {
    String uidString = "";
    for (byte i = 0; i < mfrc522.uid.size; i++) {
       uidString += String(mfrc522.uid.uidByte[i] < 0x10 ? "0" : "");
       uidString += String(mfrc522.uid.uidByte[i], HEX);
    }
    uidString.toUpperCase();
    
    // Kirim UID ke Python
    Serial.print("UID:");
    Serial.println(uidString);

    // Halt RFID
    mfrc522.PICC_HaltA();
    mfrc522.PCD_StopCrypto1();
  }

  // --- 2. BAGIAN TERIMA PERINTAH DARI PYTHON ---
  if (Serial.available() > 0) {
    String command = Serial.readStringUntil('\n');
    command.trim(); 

    if (command == "BUKA") {
      aksesDiterima();
    } else if (command == "TOLAK") {
      aksesDitolak();
    }
  }
}

// --- FUNGSI POSITIF (SUKSES) ---
// LED Nyala, Bunyi Happy
void aksesDiterima() {
  digitalWrite(LED_PIN, HIGH); // LED NYALA
  
  // Bunyi "Ding-Dong" (Nada Tinggi)
  tone(BUZZER_PIN, 2000); // 2000 Hz
  delay(200);
  tone(BUZZER_PIN, 2500); // Naik ke 2500 Hz
  delay(400);
  noTone(BUZZER_PIN);     // Matikan suara
  
  delay(3000); // Biarkan LED nyala 3 detik (Simulasi gerbang buka)
  
  digitalWrite(LED_PIN, LOW); // Matikan LED setelah selesai
}

// --- FUNGSI NEGATIF (GAGAL) ---
// LED Tetap Mati, Bunyi Error
void aksesDitolak() {
  digitalWrite(LED_PIN, LOW); // Pastikan LED MATI
  
  // Bunyi "Tet-Tet-Tet" (Nada Rendah & Cepat)
  for(int i=0; i<3; i++){
    tone(BUZZER_PIN, 500); // 500 Hz (Suara berat)
    delay(100);
    noTone(BUZZER_PIN);
    delay(100);
  }
}