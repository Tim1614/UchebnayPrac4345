#include <Servo.h>

Servo myServo;

const int lightSensorPin = A0;
const int servoPin = 9;

int lightValue = 0;
int servoAngle = 90;

String receivedCommand = "";

void setup() {
  Serial.begin(9600);
  myServo.attach(servoPin);
  myServo.write(servoAngle);
}

void loop() {

  lightValue = analogRead(lightSensorPin);

  Serial.println(lightValue);

  while (Serial.available() > 0) {

    char symbol = Serial.read();

    if (symbol == '\n') {

      receivedCommand.trim();

      if (receivedCommand.length() > 0) {

        servoAngle = receivedCommand.toInt();

        servoAngle = constrain(servoAngle, 0, 180);

        myServo.write(servoAngle);
      }

      receivedCommand = "";
    }
    else if (symbol != '\r') {
      receivedCommand += symbol;
    }
  }

  delay(100);
}