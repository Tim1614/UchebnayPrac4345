
import serial
import time


class SerialManager:

    def __init__(self, port="COM4", baudrate=9600):
        self.port = port
        self.baudrate = baudrate
        self.arduino = None

    def connect(self):
        self.arduino = serial.Serial(
            self.port, self.baudrate, timeout=0.1
        )
        time.sleep(2)
        self.arduino.reset_input_buffer()

    def read_light(self):
        values = []

        if self.arduino and self.arduino.is_open:
            while self.arduino.in_waiting:
                line = self.arduino.readline().decode(
                    errors="ignore"
                ).strip()

                try:
                    value = int(line)
                    if 0 <= value <= 1023:
                        values.append(value)
                except ValueError:
                    pass

        return values

    def send_angle(self, angle):
        if self.arduino and self.arduino.is_open:
            self.arduino.write(f"{angle}\n".encode())

    def close(self):
        if self.arduino and self.arduino.is_open:
            self.arduino.close()
