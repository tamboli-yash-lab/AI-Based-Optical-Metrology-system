#include <WiFi.h>
#include <HTTPClient.h>
#include <Wire.h>
#include <Adafruit_BMP280.h>
#include <DHT.h>

// Display
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

// WiFi
const char* ssid = "OPPO_Reno7_5G";
const char* password = "123456789";

// SAME SCRIPT URL
String serverName = "https://script.google.com/macros/s/AKfycbzUBc91aA3-eqzybMISTQjylGXZb52iRHlbM-3fZIo2IRu0sWY9Z5GLixmT4SORyAMeGA/exec";

// Time
const char* ntpServer = "pool.ntp.org";
const long gmtOffset_sec = 19800;
const int daylightOffset_sec = 0;

int lastSecond = -1;

// Sensors
Adafruit_BMP280 bmp;

#define DHTPIN 4
#define DHTTYPE DHT22
DHT dht(DHTPIN, DHTTYPE);

// Display
#define SCREEN_WIDTH 128
#define SCREEN_HEIGHT 64
Adafruit_SSD1306 display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, -1);

// Variables
float temperature;
float pressure;
float humidity;

void setup() {
  Serial.begin(115200);
  Wire.begin();

  // WiFi
  WiFi.begin(ssid, password);
  Serial.print("Connecting WiFi");

  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }

  Serial.println("\nConnected!");
  Serial.println("DEVICE: START");

  // Time sync
  configTime(gmtOffset_sec, daylightOffset_sec, ntpServer);

  // Sensors
  if (!bmp.begin(0x76)) {
    Serial.println("BMP280 ERROR");
    while (1);
  }

  dht.begin();

  // Display
  if (!display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) {
    Serial.println("OLED ERROR");
    while (1);
  }

  display.clearDisplay();
  display.setTextSize(1);
  display.setTextColor(WHITE);
}

void readSensors() {
  temperature = bmp.readTemperature();
  pressure = bmp.readPressure() / 100.0;
  humidity = dht.readHumidity();

  Serial.println("------ DATA ------");
  Serial.print("Temp: "); Serial.println(temperature);
  Serial.print("Hum: "); Serial.println(humidity);
  Serial.print("Pres: "); Serial.println(pressure);
}

void updateDisplay() {
  display.clearDisplay();

  display.setCursor(0, 0);
  display.println("START NODE");

  display.setCursor(0, 15);
  display.print("Temp: ");
  display.print(temperature);

  display.setCursor(0, 30);
  display.print("Hum: ");
  display.print(humidity);

  display.setCursor(0, 45);
  display.print("Pres: ");
  display.print(pressure);

  display.display();
}

void sendData() {

  if (WiFi.status() == WL_CONNECTED) {

    HTTPClient http;

    String url = serverName;
    url += "?device=start";   // 🔴 ONLY CHANGE
    url += "&temperature=" + String(temperature, 2);
    url += "&humidity=" + String(humidity, 2);
    url += "&pressure=" + String(pressure, 2);

    Serial.println("Sending URL:");
    Serial.println(url);

    http.begin(url);
    http.setFollowRedirects(HTTPC_STRICT_FOLLOW_REDIRECTS);

    int code = http.GET();

    Serial.print("HTTP Code: ");
    Serial.println(code);

    http.end();
  }
}

void loop() {

  struct tm timeinfo;

  if (getLocalTime(&timeinfo)) {

    int second = timeinfo.tm_sec;

    if (second != lastSecond) {

      lastSecond = second;

      Serial.printf("Time: %02d:%02d:%02d\n",
                    timeinfo.tm_hour,
                    timeinfo.tm_min,
                    timeinfo.tm_sec);

      if (second == 0 || second == 20 || second == 40) {

        Serial.println("📡 LOGGING...");

        readSensors();
        updateDisplay();
        sendData();
      }
    }
  }
}