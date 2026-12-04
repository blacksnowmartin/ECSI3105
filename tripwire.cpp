#include <HardwareSerial.h>
#include <esp_task_wdt.h>

// --- Pin Definitions ---
#define TRIPWIRE_PIN 14   // Connected to GND via perimeter wire
#define RELAY_PIN 26      // Triggers siren, beehive speaker & strobe lights
#define BATTERY_PIN 34    // Analog input via voltage divider (12V battery monitoring)
#define STATUS_LED 2      // Onboard ESP32 LED for visual heartbeat
#define SIM800_TX 17      // ESP32 TX -> SIM800L RX
#define SIM800_RX 16      // ESP32 RX -> SIM800L TX

// --- System Constants ---
#define WDT_TIMEOUT 15                 // Watchdog timeout in seconds
#define DEBOUNCE_DELAY 150             // ms to confirm genuine wire break
#define DETER_ON_DURATION 30000        // 30s deterrent active phase
#define DETER_OFF_DURATION 5000        // 5s deterrent rest phase (saves battery)
#define LOW_BATT_THRESHOLD 11.4        // Minimum safe voltage for 12V lead-acid battery
#define BATT_CHECK_INTERVAL 3600000    // Check battery every 1 hour (in ms)

// --- Phone Numbers (Kenya +254 format) ---
const char* FARMER_PHONE = "+2547XXXXXXXX";
const char* RANGER_PHONE = "+2547YYYYYYYY";
const char* ZONE_NAME = "Farm Zone A";

HardwareSerial sim800(2);

// --- State Variables ---
bool alertSent = false;
bool lowBattAlertSent = false;
bool deterrentActive = false;
unsigned long breachStartTime = 0;
unsigned long pulseTimer = 0;
unsigned long lastDebounceTime = 0;
unsigned long lastBattCheck = 0;
unsigned long lastHeartbeat = 0;
int lastReading = LOW;
int stableWireState = LOW;

void setup() {
  Serial.begin(115200);
  sim800.begin(9600, SERIAL_8N1, SIM800_RX, SIM800_TX);

  pinMode(TRIPWIRE_PIN, INPUT_PULLUP);
  pinMode(RELAY_PIN, OUTPUT);
  pinMode(STATUS_LED, OUTPUT);
  digitalWrite(RELAY_PIN, LOW); // Keep deterrent off initially

  // Initialize Watchdog Timer to recover from remote hangs
  esp_task_wdt_init(WDT_TIMEOUT, true);
  esp_task_wdt_add(NULL);

  Serial.println("Initializing Elephant Deterrent System...");
  initSIM800();
  
  Serial.println("System Armed and Monitoring Perimeter.");
}

void loop() {
  esp_task_wdt_reset(); // Feed watchdog timer
  unsigned long currentMillis = millis();

  // 1. Visual Heartbeat (blinks every 2s to show system is alive)
  if (currentMillis - lastHeartbeat >= 2000) {
    lastHeartbeat = currentMillis;
    digitalWrite(STATUS_LED, !digitalRead(STATUS_LED));
  }

  // 2. Debounced Tripwire Reading (prevents false alarms from wind/branches)
  int reading = digitalRead(TRIPWIRE_PIN);
  if (reading != lastReading) {
    lastDebounceTime = currentMillis;
  }

  if ((currentMillis - lastDebounceTime) > DEBOUNCE_DELAY) {
    if (reading != stableWireState) {
      stableWireState = reading;
    }
  }
  lastReading = reading;

  // 3. Breach Logic
  if (stableWireState == HIGH) {
    handleBreach(currentMillis);
  } else {
    resetSystem();
  }

  // 4. Periodic Battery Health Check
  if (currentMillis - lastBattCheck >= BATT_CHECK_INTERVAL) {
    lastBattCheck = currentMillis;
    checkBatteryHealth();
  }
}

void handleBreach(unsigned long currentMillis) {
  // First moment of confirmed breach
  if (!alertSent) {
    Serial.println("BREACH DETECTED! Triggering deterrent...");
    digitalWrite(RELAY_PIN, HIGH);
    deterrentActive = true;
    pulseTimer = currentMillis;

    float battVolts = readBatteryVoltage();
    char message[160];
    snprintf(message, sizeof(message), 
             "TAHADHARI! Ndovu wameingia shambani. Perimeter breached at %s. Battery: %.1fV", 
             ZONE_NAME, battVolts);

    sendSMSWithRetry(FARMER_PHONE, message, 2);
    sendSMSWithRetry(RANGER_PHONE, message, 2);
    alertSent = true;
  }

  // Non-blocking pulse control (30s ON, 5s OFF) to preserve battery
  if (deterrentActive && (currentMillis - pulseTimer >= DETER_ON_DURATION)) {
    digitalWrite(RELAY_PIN, LOW);
    deterrentActive = false;
    pulseTimer = currentMillis;
    Serial.println("Deterrent resting (5s) to conserve power...");
  } else if (!deterrentActive && (currentMillis - pulseTimer >= DETER_OFF_DURATION)) {
    digitalWrite(RELAY_PIN, HIGH);
    deterrentActive = true;
    pulseTimer = currentMillis;
    Serial.println("Deterrent pulsing ON (30s)...");
  }
}

void resetSystem() {
  if (alertSent || deterrentActive) {
    Serial.println("Perimeter wire restored. Disarming deterrent.");
    digitalWrite(RELAY_PIN, LOW);
    deterrentActive = false;
    alertSent = false;
  }
}

void initSIM800() {
  // Wait for module to register on network
  for (int i = 0; i < 10; i++) {
    esp_task_wdt_reset();
    if (sendATCommand("AT", "OK", 1000)) break;
    delay(500);
  }
  sendATCommand("AT+CMGF=1", "OK", 1000);   // Text mode
  sendATCommand("AT+CNMI=0,0,0,0,0", "OK", 1000); // Disable incoming SMS spam
  sendATCommand("AT+CSQ", "OK", 1000);      // Log signal strength to Serial
}

bool sendSMSWithRetry(const char* phoneNumber, const char* text, int maxRetries) {
  for (int attempt = 1; attempt <= maxRetries; attempt++) {
    esp_task_wdt_reset();
    Serial.printf("Sending SMS to %s (Attempt %d/%d)...\n", phoneNumber, attempt, maxRetries);
    
    sim800.print("AT+CMGS=\"");
    sim800.print(phoneNumber);
    sim800.println("\"");

    if (waitForResponse(">", 3000)) {
      sim800.print(text);
      delay(200);
      sim800.write(26); // CTRL+Z
      
      if (waitForResponse("OK", 10000)) {
        Serial.println("SMS sent successfully!");
        return true;
      }
    }
    Serial.println("SMS failed. Retrying...");
    delay(2000);
  }
  return false;
}

bool sendATCommand(const char* cmd, const char* expectedResponse, unsigned long timeout) {
  sim800.println(cmd);
  return waitForResponse(expectedResponse, timeout);
}

bool waitForResponse(const char* expected, unsigned long timeout) {
  unsigned long start = millis();
  String response = "";
  while (millis() - start < timeout) {
    esp_task_wdt_reset();
    while (sim800.available()) {
      char c = sim800.read();
      response += c;
      Serial.write(c);
    }
    if (response.indexOf(expected) != -1) {
      return true;
    }
  }
  return false;
}

float readBatteryVoltage() {
  // Assumes a voltage divider scaling 15V down to 3.3V (factor ~4.54)
  int raw = analogRead(BATTERY_PIN);
  float pinVoltage = (raw / 4095.0) * 3.3;
  return pinVoltage * 4.54; 
}

void checkBatteryHealth() {
  float voltage = readBatteryVoltage();
  Serial.printf("Battery Voltage Check: %.2fV\n", voltage);
  
  if (voltage > 5.0 && voltage < LOW_BATT_THRESHOLD && !lowBattAlertSent) {
    char msg[120];
    snprintf(msg, sizeof(msg), "WARNING: Low battery (%.1fV) at %s elephant deterrent.", voltage, ZONE_NAME);
    sendSMSWithRetry(FARMER_PHONE, msg, 2);
    lowBattAlertSent = true;
  } else if (voltage >= LOW_BATT_THRESHOLD + 0.5) {
    lowBattAlertSent = false; // Reset alert once solar charges battery back up
  }
}
