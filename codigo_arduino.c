#include <WiFi.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>
#include <DHT.h>
#include <Wire.h>
#include <BH1750.h>

// --- CONFIG Wi-Fi ---
const char* ssid = "";
const char* password = "";

// 🔗 URL do endpoint Django
const char* serverUrl = ""

// 🔑 Chave de API do vaso ("Pot")
const char* apiKey = "";  // substitua pela chave do pot no Django

// --- PINOS ---
#define DHTPIN 4
#define DHTTYPE DHT22
#define SOIL_PIN 34

DHT dht(DHTPIN, DHTTYPE);
BH1750 lightMeter;

void setup() {
  Serial.begin(115200);
  delay(1000);

  // Sensores
  dht.begin();
  Wire.begin(21, 22);  // SDA, SCL
  lightMeter.begin();

  // Wi-Fi
  Serial.println("Conectando Wi-Fi...");
  WiFi.begin(ssid, password);
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("\n✅ Wi-Fi conectado!");
}

void loop() {
  if (WiFi.status() == WL_CONNECTED) {
    // --- Leituras dos sensores ---
    float airTemp = dht.readTemperature();
    float airHum = dht.readHumidity();
    int rawSoil = analogRead(SOIL_PIN);
    float lux = lightMeter.readLightLevel();

    // --- Calibração do FC-28 ---
    int seco = 3500, molhado = 1200;
    float soilMoist = map(rawSoil, seco, molhado, 0, 100);
    soilMoist = constrain(soilMoist, 0, 100);

    if (isnan(airTemp) || isnan(airHum)) {
      Serial.println("⚠️ Falha ao ler DHT22!");
      delay(2000);
      return;
    }

    // --- Exibe no monitor serial ---
    Serial.printf("🌡️ %.1f°C | 💧 %.1f%% | 🌱 %.0f%% | ☀️ %.0f lx\n",
                  airTemp, airHum, soilMoist, lux);

    // --- Monta JSON no formato esperado ---
    StaticJsonDocument<256> doc;
    doc["pot_slug"] = "sala";  // <--- adicionado aqui!

    JsonObject readings = doc.createNestedObject("readings");
    readings["temperature"] = airTemp;
    readings["humidity"] = airHum;
    readings["soil_moisture"] = soilMoist;
    readings["light"] = lux;

    String payload;
    serializeJson(doc, payload);

    // --- Envia para o servidor Django ---
    HTTPClient http;
    http.begin(serverUrl);
    http.addHeader("Content-Type", "application/json");
    http.addHeader("X-API-Key", apiKey); // <--- cabeçalho correto

    int code = http.POST(payload);
    if (code > 0) {
      Serial.printf("➡️ HTTP %d | %s\n", code, http.getString().c_str());
    } else {
      Serial.printf("❌ Erro HTTP: %d\n", code);
    }

    http.end();
  } else {
    Serial.println("Reconectando Wi-Fi...");
    WiFi.begin(ssid, password);
  }

  delay(2000); // Envia a cada 10 segundos
}

