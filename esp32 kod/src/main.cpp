#include <Arduino.h>
#include <WiFi.h>
#include <HTTPClient.h>
#include <SPI.h>
#include <MFRC522.h>
#include <ArduinoJson.h>

// definiramo pinove za RFID čitač i buzzer
#define RST_PIN 22
#define SS_PIN 21
#define BUZZER_PIN 27

MFRC522 mfrc522(SS_PIN, RST_PIN); // objekt za RFID čitač

// WiFi podaci za spajanje
const char* ssid = "Galaxy A14 5G 9466";
const char* password = "mreza1221";

// adresa Flask servera kojem šaljemo podatke
const char* serverUrl = "http://10.173.207.151:5000/scan";

// spremamo UID trenutno prijavljenog radnika
String current_active_user_uid = "";

// funkcija za bip zvuk na buzzeru
void beep(int duration = 100) {
  tone(BUZZER_PIN, 1000);   // pokreće ton na 1000 Hz
  delay(duration);          // zvuk traje koliko je zadano
  noTone(BUZZER_PIN);       // gasi ton
}

// funkcija vraća UID kartice/tag-a ako je očitan
String getUID() {
  // provjerava ima li nova kartica i da li je očitana
  if (!mfrc522.PICC_IsNewCardPresent() || !mfrc522.PICC_ReadCardSerial()) {
    return ""; // nema nove kartice -> vraća prazan string
  }

  // sastavlja UID u heksadecimalnom obliku
  String uidStr = "";
  for (byte i = 0; i < mfrc522.uid.size; i++) {
    uidStr += String(mfrc522.uid.uidByte[i] < 0x10 ? "0" : "");
    uidStr += String(mfrc522.uid.uidByte[i], HEX);
  }

  uidStr.toUpperCase();     // pretvara u velika slova
  mfrc522.PICC_HaltA();     // zaustavlja čitanje kartice
  return uidStr;            // vraća UID kao string
}

// funkcija šalje UID serveru i obrađuje odgovor
bool sendScanDataToServer(String scannedUid) {
  if (WiFi.status() != WL_CONNECTED) {
    Serial.println("WiFi nije povezan!");
    return false;
  }

  HTTPClient http;
  http.begin(serverUrl);                         // priprema konekciju
  http.addHeader("Content-Type", "application/json"); // definira da šaljemo JSON

  // formira JSON sa skeniranim UID-om
  StaticJsonDocument<200> jsonDoc;
  jsonDoc["scanned_uid"] = scannedUid;

  String jsonString;
  serializeJson(jsonDoc, jsonString);

  Serial.print("Šaljem JSON: ");
  Serial.println(jsonString);

  // šalje POST zahtjev na server
  int httpResponseCode = http.POST(jsonString);
  Serial.print("HTTP odgovor kod: ");
  Serial.println(httpResponseCode);

  // ako server vrati 200 OK
  if (httpResponseCode == HTTP_CODE_OK) {
    String response = http.getString(); // preuzima odgovor servera
    Serial.print("Odgovor servera: ");
    Serial.println(response);

    // parsira JSON odgovor servera
    StaticJsonDocument<200> responseDoc;
    DeserializationError error = deserializeJson(responseDoc, response);

    if (error) {
      Serial.print(F("deserializeJson() failed: "));
      Serial.println(error.f_str());
      http.end();
      return false;
    }

    // čitanje polja iz odgovora
    String status = responseDoc["status"].as<String>();
    String type = responseDoc["type"].as<String>(); // može biti "user" ili "position"

    // ako je sve u redu
    if (status == "OK") {
      if (type == "user") {
        // server javlja da je ovo radnik (user) -> prijava novog radnika
        current_active_user_uid = responseDoc["user_uid"].as<String>();
        Serial.print("Novi radnik uspješno prijavljen: ");
        Serial.println(current_active_user_uid);
        Serial.println("Sada čekam skeniranja pozicija za ovog radnika.");
      } else if (type == "position") {
        // server javlja da je ovo pozicija -> bilježi se lokacija radnika
        Serial.print("Pozicija uspješno zabilježena za radnika: ");
        Serial.println(current_active_user_uid);
      }
      return true;
    } else {
      // ako server vrati grešku (npr. UID nije poznat)
      Serial.print("Greška od servera: ");
      Serial.println(responseDoc["message"].as<String>());
      return false;
    }
  } else {
    // ako HTTP zahtjev nije prošao
    String response_body = http.getString();
    Serial.printf("Greška pri HTTP zahtjevu: %s. Tijelo odgovora: %s\n",
                  http.errorToString(httpResponseCode).c_str(),
                  response_body.c_str());
    return false;
  }
}

// inicijalizacija sustava
void setup() {
  Serial.begin(115200);

  // definiranje SPI pinova za RFID
  SPI.begin(18, 19, 23, SS_PIN);

  pinMode(BUZZER_PIN, OUTPUT);   // buzzer kao izlaz
  digitalWrite(BUZZER_PIN, LOW);

  // spajanje na WiFi mrežu
  Serial.println("Povezivanje na WiFi...");
  WiFi.begin(ssid, password);

  // čeka dok se ne spoji na WiFi
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }

  Serial.println("\nWiFi povezan!");
  beep(); // kratki beep znači da je povezano

  // inicijalizacija RFID čitača
  mfrc522.PCD_Init();
  Serial.println("RFID inicijaliziran.");
  Serial.println("Sustav spreman. Skenirajte tag.");
}

// glavna petlja
void loop() {
  String scannedUID = getUID(); // pokušava očitati karticu

  // ako nema očitanog taga
  if (scannedUID == "") {
    delay(100); // kratka pauza
    return;
  }

  // ako je isti UID kao trenutno prijavljeni radnik -> ignorira ponovno skeniranje
  if (scannedUID == current_active_user_uid) {
    Serial.println("Skeniran je isti aktivni radnik. Ignoriram ponovno skeniranje.");
    beep(200); // duži bip znači ignorirano
    delay(1000);
    return;
  }

  // ispisuje očitani UID
  Serial.print("Skeniran novi UID: ");
  Serial.println(scannedUID);

  // šalje UID serveru (server odlučuje je li to user ili pozicija)
  if (sendScanDataToServer(scannedUID)) {
    beep(); // uspješno slanje -> kratak bip
  } else {
    Serial.println("Greška pri slanju podataka serveru.");
    beep(500); // neuspješno slanje -> duži bip
  }

  delay(1500); // mala pauza između dva skeniranja
}

