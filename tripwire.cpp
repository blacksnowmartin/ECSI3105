#include <HardwareSerial.h>

// Pin Definitions
#define TRIPWIRE_PIN 14     // Connected to GND via perimeter wire
#define RELAY_PIN 26        // Triggers siren/beehive speaker & strobe lights
#define SIM800_TX 17        // ESP32 TX to SIM800L RX
#define SIM800_RX 16        // ESP32 RX to SIM800L TX

HardwareSerial sim800(2);

// Phone numbers for alerts (Include country code +254 for Kenya)
const String FARMER_PHONE = "+2547XXXXXXXX"; 
const String RANGER_PHONE = "+2547YYYYYYYY"; 

bool alertSent = false;

void setup() {
  Serial.begin(115200);
  sim800.begin(9600, SERIAL_8N1, SIM800_RX, SIM800_TX);

  // Configure tripwire with internal pull-up resistor.
  // When wire is intact, pin reads LOW. When elephant snaps wire, pin reads HIGH.
  pinMode(TRIPWIRE_PIN, INPUT_PULLUP);
  
  pinMode(RELAY_PIN, OUTPUT);
  digitalWrite(RELAY_PIN, LOW); // Keep deterrent off initially

  Serial.println("Initializing System...");
  delay(5000); // Wait for SIM800L to connect to network
  
  sendATCommand("AT");
  sendATCommand("AT+CMGF=1"); // Set SMS mode to text
  Serial.println("System Armed and Monitoring Farm Perimeter.");
}

void loop() {
  int wireState = digitalRead(TRIPWIRE_PIN);

  // Check if the perimeter wire has been broken
  if (wireState == HIGH) {
    Serial.println("BREACH DETECTED! Elephant crossing perimeter.");
    
    // 1. Trigger Acoustic & Light Deterrent immediately
    digitalWrite(RELAY_PIN, HIGH); 

    // 2. Send SMS Alerts (only once per breach to save airtime)
    if (!alertSent) {
      String message = "TAHADHARI! Ndovu wameingia shambani (Perimeter breached at Farm Zone A).";
      sendSMS(FARMER_PHONE, message);
      delay(2000);
      sendSMS(RANGER_PHONE, message);
      alertSent = true;
    }

    // Keep deterrent active for 30 seconds, then pulse to avoid battery drain
    delay(30000);
    digitalWrite(RELAY_PIN, LOW);
    delay(5000);
    
  } else {
    // Wire is intact
    digitalWrite(RELAY_PIN, LOW);
    alertSent = false; 
  }
  
  delay(500); // Check perimeter twice per second
}

void sendSMS(String phoneNumber, String text) {
  Serial.println("Sending SMS to " + phoneNumber);
  sim800.println("AT+CMGS=\"" + phoneNumber + "\"");
  delay(1000);
  sim800.print(text);
  delay(500);
  sim800.write(26); // ASCII code for CTRL+Z to send SMS
  delay(3000);
}

void sendATCommand(String cmd) {
  sim800.println(cmd);
  delay(1000);
  while (sim800.available()) {
    Serial.write(sim800.read());
  }
}
