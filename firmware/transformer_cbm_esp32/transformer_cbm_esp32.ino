/**
 * =============================================================================
 * TRANSFORMER CONDITION MONITORING & PREDICTIVE THERMAL MANAGEMENT SYSTEM
 * Platform: ESP32-WROOM-32 / ATX SMPS Multi-Rail Conditioning Bench
 * Document Reference: CBM-ESP32-BENCH-TEST-2026-V1.0
 * 
 * Hardware Subsystems Integrated:
 *  1. Multi-Rail DC Power Telemetry (3x INA219 at 0x40, 0x41, 0x44 on GPIO 21/22)
 *  2. Dual-Zone Digital Thermal Monitoring (Dallas DS18B20 on GPIO 32)
 *  3. Ultrasonic 25 kHz PWM Forced-Air Cooling (Toshiba TB6612FNG on GPIO 16/17)
 *  4. SMPS Master Power Interlock (2N3904 NPN driver on GPIO 4 for PS_ON#)
 *  5. Local Alphanumeric HMI (Direct 4-Bit Parallel 1602 LCD on GPIO 13,14,27,26,25,33)
 *  6. Front-Panel Operator Controls:
 *     - Short Tap (< 1.5s): Cycle 1602 LCD screen carousel immediately
 *     - Long Hold (>= 2.0s): Toggle Local SoftAP & Embedded Web Console
 *     - Master Rocker Interlock: GPIO 23 (Active-LOW hardware isolation)
 *     - Multi-Pattern Status LED: GPIO 18 (Normal, AP, Disconnected, Trip)
 *  7. Cloudflare Worker Edge Telemetry & Bi-directional Remote Commands
 *  8. Local Embedded Zero-CDN Web Portal (PROGMEM) with Captive DNS Server
 *  9. Non-Volatile Flash Wi-Fi Provisioning Engine (ESP32 Preferences / NVS)
 * =============================================================================
 */

#include <Arduino.h>
#include <Wire.h>
#include <WiFi.h>
#include <WebServer.h>
#include <DNSServer.h>
#include <Preferences.h>
#include <HTTPClient.h>
#include <WiFiClientSecure.h>
#include <ArduinoJson.h>
#include <LiquidCrystal.h>
#include <OneWire.h>
#include <DallasTemperature.h>
#include <Adafruit_INA219.h>

#include "local_portal_html.h"

// =============================================================================
// 1. PIN CONFIGURATION (MAPPED DIRECTLY FROM HARDWARE COMMISSIONING REPORT)
// =============================================================================

// --- SMPS Master Interlock (PS_ON#) ---
constexpr uint8_t PIN_PS_ON           = 4;   // GPIO 4 -> 1kΩ -> 2N3904 base -> SMPS PS_ON# (active-LOW)

// --- Direct 4-Bit Parallel 1602 LCD Bus ---
// NOTE: RW is tied to GND. GPIO 12 is strictly excluded to prevent flash strapping voltage corruption.
constexpr uint8_t PIN_LCD_RS          = 13;  // LCD RS (Pin 4)
constexpr uint8_t PIN_LCD_EN          = 14;  // LCD E  (Pin 6)
constexpr uint8_t PIN_LCD_D4          = 27;  // LCD D4 (Pin 11)
constexpr uint8_t PIN_LCD_D5          = 26;  // LCD D5 (Pin 12)
constexpr uint8_t PIN_LCD_D6          = 25;  // LCD D6 (Pin 13)
constexpr uint8_t PIN_LCD_D7          = 33;  // LCD D7 (Pin 14)

// --- Ultrasonic Cooling Fan Actuation (TB6612FNG) ---
constexpr uint8_t PIN_FAN_DIR         = 16;  // TB6612 AIN1 (Direction: HIGH = Forward)
constexpr uint8_t PIN_FAN_PWM         = 17;  // TB6612 PWMA (25 kHz Ultrasonic PWM)

// --- Front-Panel Controls & Status Signaling ---
constexpr uint8_t PIN_STATUS_LED      = 18;  // Active-HIGH status LED (via 330Ω)
constexpr uint8_t PIN_BTN_SETUP       = 19;  // Tactile push button (INPUT_PULLUP, active-LOW)
constexpr uint8_t PIN_SW_ROCKER       = 23;  // Master rocker interlock switch (INPUT_PULLUP, active-LOW)

// --- Hardware I2C Bus (Triple INA219 Power Monitors) ---
constexpr uint8_t PIN_I2C_SDA         = 21;  // Hardware I2C SDA
constexpr uint8_t PIN_I2C_SCL         = 22;  // Hardware I2C SCL

// --- Dallas 1-Wire Digital Thermal Bus ---
constexpr uint8_t PIN_ONEWIRE_DQ      = 32;  // DS18B20 multi-drop with 4.7kΩ pull-up to 3.3V

// =============================================================================
// 2. NETWORK, STORAGE & CLOUD CREDENTIALS
// =============================================================================
const char* DEFAULT_WIFI_SSID = "YOUR_WIFI_SSID";
const char* DEFAULT_WIFI_PASS = "YOUR_WIFI_PASSWORD";

String cfg_ssid = "";
String cfg_pass = "";

// SoftAP & Local Console Configuration
const char* AP_SSID = "TRANSFORMER-CBM-AP";
const char* AP_PASS = "12345678";
IPAddress apIP(192, 168, 4, 1);
IPAddress netMsk(255, 255, 255, 0);
const byte DNS_PORT = 53;
bool apModeActive = false;

// Cloudflare Worker Production Telemetry Ingestion Endpoint
const char* CLOUD_API_URL = "https://transformer-cbm.kumarisselva68.workers.dev/api/telemetry";
const char* DEVICE_KEY    = "cbm_esp32_sec_key_2026";
const char* DEVICE_ID     = "TRANSFORMER_01";

// =============================================================================
// 3. HARDWARE CONSTANTS & SAFETY BOUNDS
// =============================================================================
constexpr uint32_t PWM_FREQUENCY      = 25000; // 25 kHz ultrasonic carrier (silent, no motor whine)
constexpr uint8_t  PWM_RESOLUTION     = 8;     // 8-bit resolution (duty 0-255)
constexpr uint32_t DEBOUNCE_MS        = 40;    // 40ms non-blocking debounce window

// Engineering Thermal & Electrical Trip Limits
constexpr float CORE_TRIP_LIMIT_C     = 65.0f; // Static hardware trip limit (°C)
constexpr float PRED_TRIP_LIMIT_C     = 70.0f; // Predictive rolling regression trip limit (°C)
constexpr float OVERCURRENT_12V_A     = 3.00f; // Max continuous current limit on 12V rail
constexpr float OVERCURRENT_5V_A      = 2.50f; // Max continuous current limit on 5V rail

// Trend Extrapolation & Aging Model Parameters
constexpr float EMA_ALPHA             = 0.20f; // Exponential moving average smoothing factor
constexpr float HORIZON_SECONDS       = 30.0f; // Forward predictive time horizon

// =============================================================================
// 4. GLOBAL OBJECT INSTANTIATIONS
// =============================================================================
LiquidCrystal lcd(PIN_LCD_RS, PIN_LCD_EN, PIN_LCD_D4, PIN_LCD_D5, PIN_LCD_D6, PIN_LCD_D7);
OneWire oneWire(PIN_ONEWIRE_DQ);
DallasTemperature tempSensors(&oneWire);

// Triple INA219 Sensor Instances
Adafruit_INA219 ina12v(0x40);  // Rail 1: 12V Main Load (A0=GND, A1=GND)
Adafruit_INA219 ina5v(0x41);   // Rail 2: 5V Standby/Secondary (A0=VS+, A1=GND)
Adafruit_INA219 ina3v3(0x44);  // Rail 3: 3.3V Logic/Auxiliary (A0=GND, A1=VS+)

// Local Servers & Storage
WebServer server(80);
DNSServer dnsServer;
Preferences preferences;

// =============================================================================
// 5. SYSTEM STATE & TELEMETRY REGISTERS
// =============================================================================
struct TelemetryData {
  float t_core;          // T1: Core surface temperature (°C)
  float t_inlet;         // T2: Ambient cooling air inlet (°C)
  float t_filtered;      // EMA smoothed core temperature (°C)
  float rate_of_rise;    // dT/dt slope (°C/s)
  float t_predicted;     // Projected core temp at +30s (°C)
  float t_hotspot;       // Virtual copper winding hot-spot (IEEE C57.91)
  float aging_factor;    // Arrhenius aging acceleration factor (FAA)
  float health_index;    // Composite transformer health index (0 - 100%)

  float v_12v, i_12v, p_12v;
  float v_5v,  i_5v,  p_5v;
  float v_3v3, i_3v3, p_3v3;

  bool  pson_active;     // Main output rails energized (PS_ON# pulled low)
  bool  thermal_trip;    // Latching overtemperature protection trip
  bool  overcurrent_trip;// Latching overcurrent trip
  int   fault_code;      // 0=Normal, 1=Core Trip, 2=Pred Trip, 3=Overcurrent, 4=Comm Loss
};

TelemetryData telemetry = {
  0.0f, 0.0f, 0.0f, 0.0f, 0.0f, 0.0f, 0.0f, 100.0f,
  0.0f, 0.0f, 0.0f,
  0.0f, 0.0f, 0.0f,
  0.0f, 0.0f, 0.0f,
  false, false, false, 0
};

// Fan Control State
bool fanAutoMode = true;
int  fanDutyPercent = 0;

// INA219 Initialization State (Supports hot-reconnect calibration)
bool ina12vReady = false;
bool ina5vReady  = false;
bool ina3v3Ready = false;

// Fault Confirmation Debounce Counters (Prevents 1-sample sensor glitch trips)
uint8_t coreTripCount = 0;
uint8_t predTripCount = 0;
uint8_t ocTripCount   = 0;

// Debounced Input Registers
struct DebouncedInput {
  uint8_t pin;
  bool lastRaw;
  bool stable;
  unsigned long changedAt;
};

DebouncedInput btnSetup = {PIN_BTN_SETUP, HIGH, HIGH, 0};
DebouncedInput swRocker = {PIN_SW_ROCKER, HIGH, HIGH, 0};

// Button Press Timing (Tap vs Long-Hold)
unsigned long btnPressStart = 0;
bool btnIsPressed = false;
bool longPressHandled = false;

// Remote Control Command Overrides
bool remotePowerAllowed = true;

// Task Timing Registers
unsigned long lastSampleTick    = 0;
unsigned long lastCloudTick     = 0;
unsigned long lastLcdTick       = 0;
unsigned long lcdHoldUntil      = 0;
unsigned long lastBlinkTick     = 0;
unsigned long lastWifiRetryTick = 0;
uint8_t lcdScreenIndex          = 0;
bool manualScreenOverride       = false;

// Forward Declarations
void printLcdRow(uint8_t row, const char* text);
void updateLcdScreen();
void setFanSpeed(int percent);
void setMainPower(bool enable);
void toggleApMode();

// =============================================================================
// 6. HELPER ROUTINES: LCD, ACTUATION, SENSORS
// =============================================================================

/**
 * Flicker-Free LCD Row Update:
 * Directly writes space-padded 16-character buffers without lcd.clear()
 */
void printLcdRow(uint8_t row, const char* text) {
  lcd.setCursor(0, row);
  bool endOfText = false;
  for (uint8_t col = 0; col < 16; col++) {
    if (!endOfText && text[col] == '\0') endOfText = true;
    lcd.write(endOfText ? ' ' : text[col]);
  }
}

/**
 * Set Ultrasonic Fan Speed (0 - 100%)
 * Compatible across ESP32 Arduino Core 2.x and 3.x
 */
void setFanSpeed(int percent) {
  percent = constrain(percent, 0, 100);
  fanDutyPercent = percent;
  int duty = map(percent, 0, 100, 0, 255);

  if (percent == 0) {
    digitalWrite(PIN_FAN_DIR, LOW);
#if defined(ESP_ARDUINO_VERSION_MAJOR) && (ESP_ARDUINO_VERSION_MAJOR >= 3)
    ledcWrite(PIN_FAN_PWM, 0);
#else
    ledcWrite(0, 0);
#endif
  } else {
    digitalWrite(PIN_FAN_DIR, HIGH); // Forward airflow
#if defined(ESP_ARDUINO_VERSION_MAJOR) && (ESP_ARDUINO_VERSION_MAJOR >= 3)
    ledcWrite(PIN_FAN_PWM, duty);
#else
    ledcWrite(0, duty);
#endif
  }
}

/**
 * Update SMPS Main Power Interlock (< 5ms cut)
 */
void setMainPower(bool enable) {
  // Enforce hardware safety trip lockouts
  if (telemetry.thermal_trip || telemetry.overcurrent_trip) {
    enable = false;
  }
  // Enforce physical rocker switch state (must be CLOSED / LOW to enable)
  if (swRocker.stable == HIGH) {
    enable = false;
  }
  // Enforce remote operator command
  if (!remotePowerAllowed) {
    enable = false;
  }

  telemetry.pson_active = enable;
  // Transistor saturated (HIGH) pulls PS_ON# to GND -> SMPS Main ON
  // Transistor cutoff (LOW) releases PS_ON# to float -> SMPS Main OFF
  digitalWrite(PIN_PS_ON, enable ? HIGH : LOW);
}

/**
 * 40ms Software Debouncer Engine
 */
bool updateDebouncedInput(DebouncedInput &input) {
  bool raw = digitalRead(input.pin);
  unsigned long now = millis();
  if (raw != input.lastRaw) {
    input.lastRaw = raw;
    input.changedAt = now;
  }
  if (raw != input.stable && (now - input.changedAt >= DEBOUNCE_MS)) {
    input.stable = raw;
    return true; // State change event
  }
  return false;
}

/**
 * Non-blocking I2C Probe Routine
 */
bool probeI2C(uint8_t address) {
  Wire.beginTransmission(address);
  return (Wire.endTransmission() == 0);
}

// =============================================================================
// 7. LOCAL WEB SERVER & CAPTIVE PORTAL ROUTING
// =============================================================================

void handleRoot() {
  server.send_P(200, "text/html", LOCAL_PORTAL_HTML);
}

void handleTelemetryApi() {
#if ARDUINOJSON_VERSION_MAJOR >= 7
  JsonDocument doc;
#else
  StaticJsonDocument<768> doc;
#endif

  doc["t_core"]         = round(telemetry.t_core * 10.0f) / 10.0f;
  doc["t_inlet"]        = round(telemetry.t_inlet * 10.0f) / 10.0f;
  doc["t_predicted"]    = round(telemetry.t_predicted * 10.0f) / 10.0f;
  doc["rate_of_rise"]   = round(telemetry.rate_of_rise * 100.0f) / 100.0f;
  doc["t_hotspot"]      = round(telemetry.t_hotspot * 10.0f) / 10.0f;
  doc["aging_factor"]   = round(telemetry.aging_factor * 1000.0f) / 1000.0f;
  doc["health_index"]   = round(telemetry.health_index * 10.0f) / 10.0f;

  doc["v_12v"]          = round(telemetry.v_12v * 100.0f) / 100.0f;
  doc["i_12v"]          = round(telemetry.i_12v * 100.0f) / 100.0f;
  doc["p_12v"]          = round(telemetry.p_12v * 100.0f) / 100.0f;

  doc["v_5v"]           = round(telemetry.v_5v * 100.0f) / 100.0f;
  doc["i_5v"]           = round(telemetry.i_5v * 100.0f) / 100.0f;
  doc["p_5v"]           = round(telemetry.p_5v * 100.0f) / 100.0f;

  doc["v_3v3"]          = round(telemetry.v_3v3 * 100.0f) / 100.0f;
  doc["i_3v3"]          = round(telemetry.i_3v3 * 100.0f) / 100.0f;
  doc["p_3v3"]          = round(telemetry.p_3v3 * 100.0f) / 100.0f;

  doc["pson_active"]    = telemetry.pson_active;
  doc["fault_code"]     = telemetry.fault_code;
  doc["fan_speed"]      = fanDutyPercent;
  doc["fan_auto"]       = fanAutoMode;
  doc["wifi_connected"] = (WiFi.status() == WL_CONNECTED);
  doc["ip_addr"]        = (WiFi.status() == WL_CONNECTED) ? WiFi.localIP().toString() : "192.168.4.1";
  doc["ap_active"]      = apModeActive;

  String output;
  serializeJson(doc, output);
  server.send(200, "application/json", output);
}

void handleControlApi() {
  if (!server.hasArg("plain")) {
    server.send(400, "application/json", "{\"status\":\"error\",\"message\":\"Missing payload\"}");
    return;
  }

#if ARDUINOJSON_VERSION_MAJOR >= 7
  JsonDocument doc;
#else
  StaticJsonDocument<256> doc;
#endif

  DeserializationError err = deserializeJson(doc, server.arg("plain"));
  if (err) {
    server.send(400, "application/json", "{\"status\":\"error\",\"message\":\"JSON parsing error\"}");
    return;
  }

  const char* action = doc["action"] | "";

  if (strcmp(action, "power") == 0) {
    int val = doc["value"] | 0;
    remotePowerAllowed = (val == 1);
    setMainPower(swRocker.stable == LOW);
    updateLcdScreen();
    Serial.printf("[LOCAL-API] Power command: %s\n", remotePowerAllowed ? "ON" : "OFF");
    server.send(200, "application/json", "{\"status\":\"ok\",\"message\":\"Main power state updated\"}");
  } else if (strcmp(action, "fan") == 0) {
    const char* mode = doc["mode"] | "AUTO";
    int speed = doc["speed"] | 50;

    if (strcmp(mode, "MANUAL") == 0) {
      fanAutoMode = false;
      setFanSpeed(speed);
      Serial.printf("[LOCAL-API] Fan set to MANUAL %d%%\n", speed);
    } else {
      fanAutoMode = true;
      Serial.println(F("[LOCAL-API] Fan restored to AUTO-PID mode"));
    }
    updateLcdScreen();
    server.send(200, "application/json", "{\"status\":\"ok\",\"message\":\"Fan modulation updated\"}");
  } else if (strcmp(action, "reset_fault") == 0) {
    if (telemetry.t_core < CORE_TRIP_LIMIT_C && telemetry.t_predicted < PRED_TRIP_LIMIT_C) {
      telemetry.thermal_trip = false;
      telemetry.overcurrent_trip = false;
      telemetry.fault_code = 0;
      coreTripCount = 0;
      predTripCount = 0;
      ocTripCount   = 0;
      remotePowerAllowed = true;
      setMainPower(swRocker.stable == LOW);
      updateLcdScreen();
      Serial.println(F("[LOCAL-API] Fault trips cleared"));
      server.send(200, "application/json", "{\"status\":\"ok\",\"message\":\"Fault cleared successfully\"}");
    } else {
      server.send(400, "application/json", "{\"status\":\"error\",\"message\":\"Cannot clear: temperature remains elevated\"}");
    }
  } else {
    server.send(400, "application/json", "{\"status\":\"error\",\"message\":\"Unknown action\"}");
  }
}

void handleWifiScanApi() {
  Serial.println(F("[WIFI] Scanning 2.4 GHz spectrum..."));
  int n = WiFi.scanNetworks();

#if ARDUINOJSON_VERSION_MAJOR >= 7
  JsonDocument doc;
  JsonArray arr = doc.to<JsonArray>();
  for (int i = 0; i < n && i < 15; ++i) {
    JsonObject obj = arr.add<JsonObject>();
    obj["ssid"] = WiFi.SSID(i);
    obj["rssi"] = WiFi.RSSI(i);
    obj["secure"] = (WiFi.encryptionType(i) != WIFI_AUTH_OPEN);
  }
#else
  StaticJsonDocument<1024> doc;
  JsonArray arr = doc.to<JsonArray>();
  for (int i = 0; i < n && i < 15; ++i) {
    JsonObject obj = arr.createNestedObject();
    obj["ssid"] = WiFi.SSID(i);
    obj["rssi"] = WiFi.RSSI(i);
    obj["secure"] = (WiFi.encryptionType(i) != WIFI_AUTH_OPEN);
  }
#endif

  String output;
  serializeJson(doc, output);
  server.send(200, "application/json", output);
}

void handleWifiSaveApi() {
  if (!server.hasArg("plain")) {
    server.send(400, "application/json", "{\"status\":\"error\",\"message\":\"Missing payload\"}");
    return;
  }

#if ARDUINOJSON_VERSION_MAJOR >= 7
  JsonDocument doc;
#else
  StaticJsonDocument<256> doc;
#endif

  deserializeJson(doc, server.arg("plain"));
  const char* newSsid = doc["ssid"] | "";
  const char* newPass = doc["pass"] | "";

  if (strlen(newSsid) == 0) {
    server.send(400, "application/json", "{\"status\":\"error\",\"message\":\"SSID cannot be blank\"}");
    return;
  }

  // Persist to Non-Volatile Flash (NVS)
  preferences.begin("cbm_cfg", false);
  preferences.putString("ssid", newSsid);
  preferences.putString("pass", newPass);
  preferences.end();

  cfg_ssid = newSsid;
  cfg_pass = newPass;

  Serial.printf("[WIFI] New credentials saved to NVS. Target SSID: %s\n", newSsid);
  server.send(200, "application/json", "{\"status\":\"ok\",\"message\":\"Credentials saved. Connecting...\"}");

  // Trigger background reconnect
  WiFi.mode(WIFI_AP_STA);
  WiFi.disconnect();
  WiFi.begin(cfg_ssid.c_str(), cfg_pass.c_str());
}

void handleNotFound() {
  if (apModeActive) {
    // Captive Portal Redirection
    server.sendHeader("Location", String("http://") + apIP.toString(), true);
    server.send(302, "text/plain", "");
  } else {
    server.send(404, "text/plain", "Endpoint not found");
  }
}

void setupLocalWebServer() {
  server.on("/", HTTP_GET, handleRoot);
  server.on("/api/telemetry", HTTP_GET, handleTelemetryApi);
  server.on("/api/control", HTTP_POST, handleControlApi);
  server.on("/api/wifi/scan", HTTP_GET, handleWifiScanApi);
  server.on("/api/wifi/save", HTTP_POST, handleWifiSaveApi);

  // Captive Portal Probe Endpoints
  server.on("/generate_204", handleRoot);
  server.on("/hotspot-detect.html", handleRoot);
  server.on("/ncsi.txt", handleRoot);
  server.onNotFound(handleNotFound);

  server.begin();
  Serial.println(F("[HTTP] Local embedded console server active on port 80"));
}

void toggleApMode() {
  if (apModeActive) {
    // Disable AP mode
    apModeActive = false;
    WiFi.softAPdisconnect(true);
    dnsServer.stop();
    Serial.println(F("[AP] SoftAP Mode deactivated. Resuming standard Station mode."));
    printLcdRow(0, "LOCAL AP: OFF   ");
    printLcdRow(1, "STATION RESUMED ");
  } else {
    // Enable AP mode
    apModeActive = true;
    WiFi.softAPConfig(apIP, apIP, netMsk);
    WiFi.softAP(AP_SSID, AP_PASS);
    dnsServer.start(DNS_PORT, "*", apIP);
    Serial.printf("[AP] SoftAP Mode activated! SSID: %s | IP: 192.168.4.1\n", AP_SSID);
    printLcdRow(0, "AP MODE ACTIVE  ");
    printLcdRow(1, "192.168.4.1     ");
  }
  unsigned long now = millis();
  lcdHoldUntil = now + 2000; // Safely hold AP notification for 2.0s (no unsigned underflow)
  lastLcdTick  = now;
}

// =============================================================================
// 8. INITIALIZATION SETUP
// =============================================================================
void setup() {
  // CRITICAL FAILSAFE: Initialize PS_ON to LOW immediately before configuring output mode
  digitalWrite(PIN_PS_ON, LOW);
  pinMode(PIN_PS_ON, OUTPUT);

  // Initialize Fan Actuation Outputs (Compatible with ESP32 Core 2.x and 3.x)
  pinMode(PIN_FAN_DIR, OUTPUT);
  digitalWrite(PIN_FAN_DIR, LOW);
#if defined(ESP_ARDUINO_VERSION_MAJOR) && (ESP_ARDUINO_VERSION_MAJOR >= 3)
  ledcAttach(PIN_FAN_PWM, PWM_FREQUENCY, PWM_RESOLUTION);
#else
  ledcSetup(0, PWM_FREQUENCY, PWM_RESOLUTION);
  ledcAttachPin(PIN_FAN_PWM, 0);
#endif
  setFanSpeed(0);

  // Initialize HMI Pins
  pinMode(PIN_STATUS_LED, OUTPUT);
  digitalWrite(PIN_STATUS_LED, LOW);
  pinMode(PIN_BTN_SETUP, INPUT_PULLUP);
  pinMode(PIN_SW_ROCKER, INPUT_PULLUP);

  // Initialize Serial Interface (CP2102 UART)
  Serial.begin(115200);
  delay(500);
  Serial.println(F("\n======================================================="));
  Serial.println(F("  TRANSFORMER CONDITION MONITORING SYSTEM (TMS-ESP32)  "));
  Serial.println(F("  Commissioning Baseline Rev 3.0 • Hardware Initialized"));
  Serial.println(F("======================================================="));

  // Initialize 4-Bit Parallel 1602 LCD
  lcd.begin(16, 2);
  lcd.noCursor();
  lcd.noBlink();
  printLcdRow(0, "TRANSFORMER CBM ");
  printLcdRow(1, "REV 3.0 INIT... ");
  delay(1200);

  // Read Non-Volatile Flash Configuration
  preferences.begin("cbm_cfg", true);
  cfg_ssid = preferences.getString("ssid", DEFAULT_WIFI_SSID);
  cfg_pass = preferences.getString("pass", DEFAULT_WIFI_PASS);
  preferences.end();

  // Initialize 1-Wire Dallas Temperature Bus
  tempSensors.begin();
  tempSensors.setWaitForConversion(false); // Non-blocking asynchronous conversion
  tempSensors.requestTemperatures();
  Serial.printf("[1-WIRE] Discovered %d Dallas temperature probes on GPIO 32\n", tempSensors.getDeviceCount());

  // Initialize Hardware I2C Bus & Triple INA219 Monitors
  Wire.begin(PIN_I2C_SDA, PIN_I2C_SCL, 100000); // 100 kHz standard clock
  
  if (probeI2C(0x40) && ina12v.begin(&Wire)) {
    ina12v.setCalibration_32V_2A();
    ina12vReady = true;
    Serial.println(F("[INA219] 12V Monitor (0x40) calibrated [OK]"));
  } else {
    Serial.println(F("[INA219] WARN: 12V Monitor (0x40) not responding on I2C"));
  }

  if (probeI2C(0x41) && ina5v.begin(&Wire)) {
    ina5v.setCalibration_32V_2A();
    ina5vReady = true;
    Serial.println(F("[INA219] 5V Monitor (0x41) calibrated [OK]"));
  } else {
    Serial.println(F("[INA219] WARN: 5V Monitor (0x41) not responding on I2C"));
  }

  if (probeI2C(0x44) && ina3v3.begin(&Wire)) {
    ina3v3.setCalibration_32V_2A();
    ina3v3Ready = true;
    Serial.println(F("[INA219] 3.3V Monitor (0x44) calibrated [OK]"));
  } else {
    Serial.println(F("[INA219] WARN: 3.3V Monitor (0x44) not responding on I2C"));
  }

  // Attempt Station Wi-Fi Connection
  printLcdRow(0, "CONNECTING WIFI ");
  printLcdRow(1, cfg_ssid.c_str());
  WiFi.mode(WIFI_AP_STA);
  WiFi.begin(cfg_ssid.c_str(), cfg_pass.c_str());
  
  unsigned long wifiStart = millis();
  while (WiFi.status() != WL_CONNECTED && (millis() - wifiStart < 7000)) {
    delay(200);
    digitalWrite(PIN_STATUS_LED, !digitalRead(PIN_STATUS_LED));
  }

  if (WiFi.status() == WL_CONNECTED) {
    Serial.printf("[WIFI] Connected! Assigned IP: %s\n", WiFi.localIP().toString().c_str());
    digitalWrite(PIN_STATUS_LED, HIGH);
    printLcdRow(0, "WIFI CONNECTED  ");
    printLcdRow(1, WiFi.localIP().toString().c_str());
  } else {
    Serial.println(F("[WIFI] Connection timeout. Activating fallback Local AP mode."));
    digitalWrite(PIN_STATUS_LED, LOW);
    toggleApMode();
  }

  // Start Embedded Local Console Server
  setupLocalWebServer();
  delay(800);

  // Sync initial physical switch states and task timers cleanly after boot
  btnSetup.lastRaw = digitalRead(PIN_BTN_SETUP);
  btnSetup.stable  = btnSetup.lastRaw;
  swRocker.lastRaw = digitalRead(PIN_SW_ROCKER);
  swRocker.stable  = swRocker.lastRaw;

  setMainPower(swRocker.stable == LOW);
  updateLcdScreen();

  unsigned long bootNow = millis();
  lastSampleTick = bootNow;
  lastLcdTick    = bootNow;
  lastCloudTick  = bootNow;
}

// =============================================================================
// 9. MATHEMATICAL PROCESSING: EMA, HORIZON, ARRHENIUS, HEALTH INDEX
// =============================================================================
void processThermalAnalytics(float rawCore, float rawInlet, float dtSeconds) {
  dtSeconds = constrain(dtSeconds, 0.5f, 10.0f);

  // DS18B20 returns -127.0C on disconnection, and 85.0C on uninitialized power-on scratchpad
  bool coreValid  = (rawCore > -40.0f && rawCore < 125.0f && rawCore != 85.0f && rawCore != -127.0f);
  bool inletValid = (rawInlet > -40.0f && rawInlet < 125.0f && rawInlet != 85.0f && rawInlet != -127.0f);

  if (coreValid) {
    telemetry.t_core = rawCore;
  } else {
    telemetry.t_core = 0.0f;
  }

  if (inletValid) {
    telemetry.t_inlet = rawInlet;
  } else {
    telemetry.t_inlet = 0.0f;
  }

  if (!coreValid) {
    telemetry.t_filtered   = 0.0f;
    telemetry.rate_of_rise = 0.0f;
    telemetry.t_predicted  = 0.0f;
    telemetry.t_hotspot    = 0.0f;
    telemetry.aging_factor = 0.0f;
    telemetry.health_index = 100.0f;
    coreTripCount = 0;
    predTripCount = 0;
    if (fanAutoMode) setFanSpeed(0);
    return;
  }

  // 2. Exponential Moving Average (EMA) Filtering
  bool firstSample = (telemetry.t_filtered <= 0.0f);
  float prevFiltered = firstSample ? telemetry.t_core : telemetry.t_filtered;
  telemetry.t_filtered = (EMA_ALPHA * telemetry.t_core) + ((1.0f - EMA_ALPHA) * prevFiltered);

  // 3. Rate of Rise (dT/dt) & 30s Linear Trend Extrapolation
  if (firstSample) {
    telemetry.rate_of_rise = 0.0f;
    telemetry.t_predicted  = telemetry.t_core;
  } else {
    telemetry.rate_of_rise = (telemetry.t_filtered - prevFiltered) / dtSeconds;
    telemetry.t_predicted  = telemetry.t_filtered + (HORIZON_SECONDS * max(0.0f, telemetry.rate_of_rise));
  }

  // 4. Virtual Winding Hot-Spot Estimation (IEEE Std C57.91)
  float deltaT = max(0.0f, telemetry.t_core - telemetry.t_inlet);
  telemetry.t_hotspot = telemetry.t_core + (0.08f * deltaT) + 2.5f;

  // 5. Arrhenius Aging Acceleration Factor (FAA) relative to 110 C (383.15 K)
  float kelvinHST = telemetry.t_hotspot + 273.15f;
  telemetry.aging_factor = exp((15000.0f / 383.15f) - (15000.0f / kelvinHST));

  // 6. Multi-Stress Composite Transformer Health Index (0 - 100%)
  float penThermal = max(0.0f, (telemetry.t_core - 45.0f) * 1.4f);
  float penAging   = min(20.0f, telemetry.aging_factor * 200.0f);
  float penTrip    = (telemetry.pson_active ? 0.0f : 15.0f) + (telemetry.fault_code > 0 ? 25.0f : 0.0f);
  telemetry.health_index = constrain(100.0f - penThermal - penAging - penTrip, 0.0f, 100.0f);

  // 7. Closed-Loop Automatic Ultrasonic Fan Modulation
  if (fanAutoMode) {
    if (telemetry.t_core < 35.0f) {
      setFanSpeed(30);  // Silent baseline airflow
    } else if (telemetry.t_core < 45.0f) {
      setFanSpeed(50);  // Moderate dissipation
    } else if (telemetry.t_core < 55.0f) {
      setFanSpeed(75);  // High-efficiency forced air
    } else {
      setFanSpeed(100); // 100% emergency maximum extraction
    }
  }

  // 8. Autonomous Supervisory Trip Logic with 3-Sample Anti-Glitch Confirmation
  if (telemetry.t_core >= (CORE_TRIP_LIMIT_C + 2.0f)) {
    // Severe overtemperature (> 67 C): immediate trip
    coreTripCount = 3;
  } else if (telemetry.t_core >= CORE_TRIP_LIMIT_C) {
    if (coreTripCount < 3) coreTripCount++;
  } else {
    coreTripCount = 0;
  }

  // Predictive trip only evaluates when transformer is warmed above 40 C to ignore cold-probe touch spikes
  if (telemetry.t_core >= 40.0f && telemetry.t_predicted >= PRED_TRIP_LIMIT_C) {
    if (predTripCount < 3) predTripCount++;
  } else {
    predTripCount = 0;
  }

  if (coreTripCount >= 3) {
    telemetry.thermal_trip = true;
    telemetry.fault_code = 1; // Core overtemperature trip
  } else if (predTripCount >= 3) {
    telemetry.thermal_trip = true;
    telemetry.fault_code = 2; // Predictive horizon trip
  }
}

// =============================================================================
// 10. ELECTRICAL TELEMETRY SAMPLING (3x INA219)
// =============================================================================
bool readInaRail(uint8_t addr, Adafruit_INA219 &dev, bool &readyFlag, const char* label,
                 float vClampThreshold, float &outV, float &outI, float &outP) {
  if (!probeI2C(addr)) {
    readyFlag = false;
    outV = 0.0f;
    outI = 0.0f;
    outP = 0.0f;
    return false;
  }

  if (!readyFlag) {
    if (dev.begin(&Wire)) {
      dev.setCalibration_32V_2A();
      readyFlag = true;
      Serial.printf("[INA219] %s (0x%02X) calibrated [OK]\n", label, addr);
    } else {
      outV = 0.0f;
      outI = 0.0f;
      outP = 0.0f;
      return false;
    }
  }

  float rawBus   = dev.getBusVoltage_V();
  float rawShunt = dev.getShuntVoltage_mV();
  float rawCurr  = dev.getCurrent_mA() / 1000.0f;

  // Reject impossible I2C bus noise / glitch samples
  if (isnan(rawBus) || isnan(rawCurr) || rawBus < -1.0f || rawBus > 33.0f || rawCurr > 15.0f || rawCurr < -5.0f) {
    Serial.printf("[INA219] WARN: %s glitch sample ignored (V=%.2f, I=%.2f)\n", label, rawBus, rawCurr);
    return false;
  }

  float vTotal = max(0.0f, rawBus + (rawShunt / 1000.0f));
  float iClean = max(0.0f, rawCurr);
  if (iClean < 0.01f) iClean = 0.0f; // Sensor noise floor suppression
  if (vTotal < vClampThreshold && iClean == 0.0f) vTotal = 0.0f; // Floating terminal clamp

  outV = vTotal;
  outI = iClean;
  outP = vTotal * iClean;
  return true;
}

void sampleElectricalTelemetry() {
  readInaRail(0x40, ina12v, ina12vReady, "12V Monitor", 0.5f, telemetry.v_12v, telemetry.i_12v, telemetry.p_12v);
  readInaRail(0x41, ina5v,  ina5vReady,  "5V Monitor",  0.5f, telemetry.v_5v,  telemetry.i_5v,  telemetry.p_5v);
  readInaRail(0x44, ina3v3, ina3v3Ready, "3.3V Monitor", 0.8f, telemetry.v_3v3, telemetry.i_3v3, telemetry.p_3v3);

  // Overcurrent Protection Evaluation (2-sample confirmation prevents 1-sample I2C glitch trips)
  if (telemetry.i_12v > OVERCURRENT_12V_A || telemetry.i_5v > OVERCURRENT_5V_A) {
    if (ocTripCount < 2) ocTripCount++;
    if (ocTripCount >= 2) {
      telemetry.overcurrent_trip = true;
      telemetry.fault_code = 3; // Overcurrent trip
    }
  } else {
    ocTripCount = 0;
  }
}

// =============================================================================
// 11. CLOUD EDGE TELEMETRY & COMMAND DISPATCH
// =============================================================================
void syncWithCloudflareEdge() {
  if (WiFi.status() != WL_CONNECTED) {
    static unsigned long lastWifiMsg = 0;
    if (millis() - lastWifiMsg > 15000) {
      lastWifiMsg = millis();
      Serial.println(F("[CLOUD] Wi-Fi not connected. Cloud telemetry sync paused."));
    }
    return;
  }

  WiFiClientSecure client;
  client.setInsecure(); // Cloudflare Edge HTTPS validation
  client.setTimeout(4);

  HTTPClient http;
  http.begin(client, CLOUD_API_URL);
  http.addHeader("Content-Type", "application/json");
  http.addHeader("X-Device-Key", DEVICE_KEY);
  http.setTimeout(3500);

  // Format Cloud JSON Payload
#if ARDUINOJSON_VERSION_MAJOR >= 7
  JsonDocument doc;
#else
  StaticJsonDocument<512> doc;
#endif

  doc["device_id"]     = DEVICE_ID;
  doc["t_core"]        = round(telemetry.t_core * 10.0f) / 10.0f;
  doc["t_inlet"]       = round(telemetry.t_inlet * 10.0f) / 10.0f;
  doc["t_predicted"]   = round(telemetry.t_predicted * 10.0f) / 10.0f;
  doc["rate_of_rise"]  = round(telemetry.rate_of_rise * 100.0f) / 100.0f;
  doc["v_12v"]         = round(telemetry.v_12v * 100.0f) / 100.0f;
  doc["i_12v"]         = round(telemetry.i_12v * 100.0f) / 100.0f;
  doc["v_5v"]          = round(telemetry.v_5v * 100.0f) / 100.0f;
  doc["i_5v"]          = round(telemetry.i_5v * 100.0f) / 100.0f;
  doc["v_3v3"]         = round(telemetry.v_3v3 * 100.0f) / 100.0f;
  doc["i_3v3"]         = round(telemetry.i_3v3 * 100.0f) / 100.0f;
  doc["pson_active"]   = telemetry.pson_active ? 1 : 0;
  doc["fault_code"]    = telemetry.fault_code;
  doc["fan_speed"]     = fanDutyPercent;

  String jsonPayload;
  serializeJson(doc, jsonPayload);

  int httpCode = http.POST(jsonPayload);

  if (httpCode == HTTP_CODE_OK) {
    Serial.printf("[CLOUD] Telemetry sync OK (HTTP 200) | Device=%s | Core=%.1f C | 12V=%.2f V\n",
                  DEVICE_ID, telemetry.t_core, telemetry.v_12v);
    String response = http.getString();
#if ARDUINOJSON_VERSION_MAJOR >= 7
    JsonDocument respDoc;
#else
    StaticJsonDocument<384> respDoc;
#endif
    DeserializationError err = deserializeJson(respDoc, response);

    if (!err) {
      const char* pendingCommand = respDoc["pending_command"] | "NONE";

      // Execute Remote Supervisory Commands from Portal
      if (strcmp(pendingCommand, "POWER_ON") == 0) {
        Serial.println(F("[COMMAND] Remote POWER_ON received from cloud"));
        remotePowerAllowed = true;
        setMainPower(swRocker.stable == LOW);
        updateLcdScreen();
      } else if (strcmp(pendingCommand, "POWER_OFF") == 0) {
        Serial.println(F("[COMMAND] Remote POWER_OFF received from cloud"));
        remotePowerAllowed = false;
        setMainPower(false);
        updateLcdScreen();
      } else if (strcmp(pendingCommand, "RESET_FAULT") == 0) {
        Serial.println(F("[COMMAND] Remote RESET_FAULT received from cloud"));
        if (telemetry.t_core < CORE_TRIP_LIMIT_C && telemetry.t_predicted < PRED_TRIP_LIMIT_C) {
          telemetry.thermal_trip = false;
          telemetry.overcurrent_trip = false;
          telemetry.fault_code = 0;
          coreTripCount = 0;
          predTripCount = 0;
          ocTripCount   = 0;
          remotePowerAllowed = true;
          setMainPower(swRocker.stable == LOW);
          updateLcdScreen();
        }
      } else if (strcmp(pendingCommand, "SET_FAN") == 0) {
        JsonObject payload = respDoc["command_payload"];
        const char* mode = payload["mode"] | "AUTO";
        int speed = payload["speed"] | 50;

        if (strcmp(mode, "MANUAL") == 0) {
          fanAutoMode = false;
          setFanSpeed(speed);
          Serial.printf("[COMMAND] Remote fan set to MANUAL %d%%\n", speed);
        } else {
          fanAutoMode = true;
          Serial.println(F("[COMMAND] Remote fan restored to AUTO mode"));
        }
        updateLcdScreen();
      }
    }
  } else {
    Serial.printf("[CLOUD] HTTP POST failed with code %d (%s)\n", httpCode, http.errorToString(httpCode).c_str());
  }

  http.end();
}

// =============================================================================
// 12. 16x2 LCD SCREEN CAROUSEL & ADVANCE
// =============================================================================
void updateLcdScreen() {
  char line1[17];
  char line2[17];

  if (telemetry.fault_code > 0 && (!manualScreenOverride || lcdScreenIndex == 5)) {
    // Priority Trip Screen (can still inspect pages 0-4 via push button)
    printLcdRow(0, "! SAFETY TRIP ! ");
    if (telemetry.fault_code == 1)      printLcdRow(1, "CORE OVERTEMP!  ");
    else if (telemetry.fault_code == 2) printLcdRow(1, "PRED RISE TRIP! ");
    else if (telemetry.fault_code == 3) printLcdRow(1, "OVERCURRENT CUT!");
    else                                printLcdRow(1, "FAULT LATCHED!  ");
    return;
  }

  switch (lcdScreenIndex) {
    case 0:
      // Screen 1: Thermal Metrics (T1, T2, Delta T, Virtual Hotspot)
      snprintf(line1, sizeof(line1), "T1:%4.1f T2:%4.1fC", telemetry.t_core, telemetry.t_inlet);
      snprintf(line2, sizeof(line2), "dT:%4.1f HST:%4.1f", (telemetry.t_core - telemetry.t_inlet), telemetry.t_hotspot);
      break;

    case 1:
      // Screen 2: Multi-Rail DC Power Telemetry
      snprintf(line1, sizeof(line1), "12V:%4.1fV %4.2fA", telemetry.v_12v, telemetry.i_12v);
      snprintf(line2, sizeof(line2), "5V:%4.2fV 3V3:%3.1f", telemetry.v_5v, telemetry.v_3v3);
      break;

    case 2:
      // Screen 3: Ultrasonic Fan & IEEE C57.91 Health Index
      snprintf(line1, sizeof(line1), "FAN:%3d%% [%s]", fanDutyPercent, fanAutoMode ? "AUTO" : "MANU");
      snprintf(line2, sizeof(line2), "HEALTH HI:%4.1f%%", telemetry.health_index);
      break;

    case 3:
      // Screen 4: Operational System State
      snprintf(line1, sizeof(line1), "RAILS: %s", telemetry.pson_active ? "ENERGIZED" : "ISOLATED ");
      if (WiFi.status() == WL_CONNECTED) {
        snprintf(line2, sizeof(line2), "IP:%s", WiFi.localIP().toString().c_str());
      } else {
        snprintf(line2, sizeof(line2), "STATE:STANDALONE");
      }
      break;

    case 4:
      // Screen 5: Local SoftAP Information
      snprintf(line1, sizeof(line1), "AP:%s", apModeActive ? "ACTIVE [ON]" : "STANDBY [OFF]");
      snprintf(line2, sizeof(line2), "%s", apModeActive ? "192.168.4.1" : "HOLD BTN FOR AP");
      break;

    default:
      snprintf(line1, sizeof(line1), "SYSTEM READY    ");
      snprintf(line2, sizeof(line2), "                ");
      break;
  }

  printLcdRow(0, line1);
  printLcdRow(1, line2);
}

void advanceLcdScreen() {
  uint8_t totalScreens = (telemetry.fault_code > 0) ? 6 : 5;
  lcdScreenIndex = (lcdScreenIndex + 1) % totalScreens;
  manualScreenOverride = true;

  unsigned long now = millis();
  lcdHoldUntil = now + 6000; // Hold manually selected screen for 6 seconds
  lastLcdTick  = now;

  updateLcdScreen();
  Serial.printf("[HMI] Button tap: Switched to LCD screen %d\n", lcdScreenIndex);
}

// =============================================================================
// 13. MAIN FREE-RUNNING REAL-TIME LOOP
// =============================================================================
void loop() {
  unsigned long now = millis();

  // --- Task 0: Handle Embedded Web Server & DNS Captive Portal ---
  server.handleClient();
  if (apModeActive) {
    dnsServer.processNextRequest();
  }

  // --- Task A: Debounced Front-Panel HMI Controls (Tap vs 2s Long-Hold) ---
  if (updateDebouncedInput(btnSetup)) {
    if (btnSetup.stable == LOW) {
      // Clean debounced press start
      btnIsPressed = true;
      btnPressStart = now;
      longPressHandled = false;
    } else {
      // Clean debounced release: if not a 2s long-press, advance LCD screen immediately
      if (btnIsPressed && !longPressHandled) {
        advanceLcdScreen();
      }
      btnIsPressed = false;
      longPressHandled = false;
    }
  }

  // Check 2.0s hold while button remains pressed LOW
  if (btnIsPressed && btnSetup.stable == LOW && !longPressHandled && (now - btnPressStart >= 2000)) {
    longPressHandled = true;
    toggleApMode();
  }

  // Master Rocker Interlock Switch (OFF -> ON clears safe latched trips per manual)
  if (updateDebouncedInput(swRocker)) {
    bool rockerOn = (swRocker.stable == LOW);
    Serial.printf("[HMI] Rocker switch state changed to %s\n", rockerOn ? "CLOSED [ON]" : "OPEN [OFF]");

    if (rockerOn && (telemetry.fault_code > 0 || telemetry.thermal_trip || telemetry.overcurrent_trip)) {
      if (telemetry.t_core < (CORE_TRIP_LIMIT_C - 5.0f) && telemetry.i_12v <= OVERCURRENT_12V_A) {
        telemetry.thermal_trip = false;
        telemetry.overcurrent_trip = false;
        telemetry.fault_code = 0;
        coreTripCount = 0;
        predTripCount = 0;
        ocTripCount   = 0;
        remotePowerAllowed = true;
        manualScreenOverride = false;
        Serial.println(F("[HMI] Latched fault cleared via rocker switch OFF->ON cycle"));
      }
    }

    setMainPower(rockerOn);
    updateLcdScreen();
  }

  // --- Task B: Enhanced LED Diagnostic Signaling ---
  if (telemetry.fault_code > 0) {
    // 100ms Rapid Strobe on Safety Trip
    if (now - lastBlinkTick >= 100) {
      lastBlinkTick = now;
      digitalWrite(PIN_STATUS_LED, !digitalRead(PIN_STATUS_LED));
    }
  } else if (apModeActive) {
    // 1 Hz Cadence Pulse (500ms ON / 500ms OFF) in Local AP Mode
    if (now - lastBlinkTick >= 500) {
      lastBlinkTick = now;
      digitalWrite(PIN_STATUS_LED, !digitalRead(PIN_STATUS_LED));
    }
  } else if (WiFi.status() != WL_CONNECTED) {
    // Industrial Double-Strobe every 2000ms when Disconnected/Standalone
    unsigned long cyclePos = now % 2000;
    bool ledOn = (cyclePos < 80) || (cyclePos >= 180 && cyclePos < 260);
    digitalWrite(PIN_STATUS_LED, ledOn ? HIGH : LOW);
  } else {
    // Solid Continuous ON when main rails are energized; OFF when isolated
    digitalWrite(PIN_STATUS_LED, telemetry.pson_active ? HIGH : LOW);
  }

  // --- Task C: Station Wi-Fi Reconnect Watchdog (Every 10s if disconnected) ---
  if (!apModeActive && WiFi.status() != WL_CONNECTED) {
    if (now - lastWifiRetryTick >= 10000) {
      lastWifiRetryTick = now;
      if (cfg_ssid.length() > 0 && cfg_ssid != "YOUR_WIFI_SSID") {
        Serial.println(F("[WIFI] Attempting background Wi-Fi reconnection..."));
        WiFi.reconnect();
      }
    }
  }

  // --- Task D: 1 Hz High-Precision Telemetry Sampling & Analytics ---
  if (now - lastSampleTick >= 1000) {
    float dtSeconds = (now - lastSampleTick) / 1000.0f;
    lastSampleTick = now;

    // Read DS18B20 Temperature Probes (retry bus discovery every 5s if 0 found at boot)
    static uint8_t oneWireRetryCounter = 0;
    int devCount = tempSensors.getDeviceCount();
    if (devCount == 0 && (++oneWireRetryCounter >= 5)) {
      oneWireRetryCounter = 0;
      tempSensors.begin();
      tempSensors.setWaitForConversion(false);
      devCount = tempSensors.getDeviceCount();
    }

    float coreTemp  = -127.0f;
    float inletTemp = -127.0f;

    if (devCount > 0) {
      coreTemp = tempSensors.getTempCByIndex(0);
      if (devCount > 1) {
        inletTemp = tempSensors.getTempCByIndex(1);
      }
    }
    tempSensors.requestTemperatures(); // Trigger next async conversion

    // Read Triple INA219 Power Monitors
    sampleElectricalTelemetry();

    // Execute EMA Filtering, Rate-of-Rise, Hotspot & Health Prognostics
    processThermalAnalytics(coreTemp, inletTemp, dtSeconds);

    // Apply Output Power Decision
    setMainPower(swRocker.stable == LOW);

    // Serial Diagnostics
    Serial.printf("[CBM-ESP32] Core=%.1f C | In=%.1f C | Pred=%.1f C | 12V=%.2fV/%.2fA | HI=%.1f%% | PS_ON=%d\n",
                  telemetry.t_core, telemetry.t_inlet, telemetry.t_predicted,
                  telemetry.v_12v, telemetry.i_12v, telemetry.health_index, telemetry.pson_active);
  }

  // --- Task E: 2.5s Alphanumeric 1602 LCD Automatic Carousel ---
  if ((long)(now - lcdHoldUntil) >= 0 && (now - lastLcdTick >= 2500)) {
    lastLcdTick = now;
    if (telemetry.fault_code > 0) {
      manualScreenOverride = false;
      lcdScreenIndex = 5;
    } else {
      manualScreenOverride = false;
      lcdScreenIndex = (lcdScreenIndex + 1) % 5;
    }
    updateLcdScreen();
  }

  // --- Task F: 3s Cloudflare Worker Edge Telemetry Sync & Command Fetch ---
  if (now - lastCloudTick >= 3000) {
    lastCloudTick = now;
    syncWithCloudflareEdge();
  }
}
