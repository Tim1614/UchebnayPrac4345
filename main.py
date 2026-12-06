import sys
import time
import sqlite3

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QTableWidgetItem, QMessageBox
)
from PySide6.QtUiTools import QUiLoader
from PySide6.QtCore import QFile, QIODevice, QTimer

from serial_manager import SerialManager


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        loader = QUiLoader()
        file = QFile("PraktikaTim.ui")
        file.open(QIODevice.ReadOnly)
        self.ui = loader.load(file)
        file.close()

        self.serial_manager = SerialManager()
        self.last_angle = None
        self.light = None
        self.angle = 90
        self.state = "Промежуточное положение"
        self.last_save = time.time()
        self.last_event = None

        with sqlite3.connect("blinds.db") as db:
            row = db.execute(
                "SELECT threshold_low, threshold_high FROM settings WHERE id=1"
            ).fetchone()

        if row is None:
            QMessageBox.critical(
                self.ui, "Ошибка",
                "Настройки базы данных не найдены. Запустите database.py."
            )
            sys.exit()

        self.low, self.high = row

        try:
            self.serial_manager.connect()
        except Exception as error:
            QMessageBox.warning(self.ui, "Ошибка Arduino", str(error))

        self.ui.radio_manual.setChecked(True)

        self.ui.button_open.clicked.connect(self.open_blinds)
        self.ui.button_close.clicked.connect(self.close_blinds)
        self.ui.btnClear.clicked.connect(self.clear_logs)
        self.ui.horizontalSlider.valueChanged.connect(self.manual_control)

        self.ui.radio_auto.toggled.connect(self.change_mode)
        self.ui.radio_manual.toggled.connect(self.change_mode)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.read_arduino)
        self.timer.start(100)

        self.load_tables()
        self.ui.show()

    def send_angle(self, angle):
        if angle != self.last_angle:
            try:
                self.serial_manager.send_angle(angle)
                self.last_angle = angle
            except Exception as error:
                print("Ошибка отправки команды:", error)

    def save_data(self, message=None):
        with sqlite3.connect("blinds.db") as db:
            cursor = db.execute("""
                INSERT INTO measurements
                (created_at, light_level, angle, state)
                VALUES (datetime('now','localtime'),?,?,?)
            """, (self.light, self.angle, self.state))

            if message:
                db.execute("""
                    INSERT INTO events (measurement_id, message)
                    VALUES (?,?)
                """, (cursor.lastrowid, message))

        self.load_tables()

    def read_arduino(self):
        try:
            values = self.serial_manager.read_light()

            for value in values:
                self.light = value
                self.ui.label_light.setText(
                    f"Освещённость: {self.light}"
                )

                if self.ui.radio_auto.isChecked():
                    if self.light < self.low:
                        angle, state = 180, "Открыто"
                    elif self.light < self.high:
                        angle, state = 90, "Промежуточное положение"
                    else:
                        angle, state = 0, "Закрыто"

                    self.angle = angle
                    self.state = state

                    self.ui.horizontalSlider.blockSignals(True)
                    self.ui.horizontalSlider.setValue(angle)
                    self.ui.horizontalSlider.blockSignals(False)

                    self.ui.label_status.setText(
                        f"Состояние: {state}"
                    )

                    self.send_angle(angle)

                    if state != self.last_event:
                        self.save_data(
                            f"Автоматический режим: {state}"
                        )
                        self.last_event = state

                if time.time() - self.last_save >= 2:
                    self.save_data()
                    self.last_save = time.time()

        except Exception as error:
            print("Ошибка чтения Arduino:", error)

    def manual_control(self, angle):
        if not self.ui.radio_manual.isChecked():
            return

        self.angle = angle

        if angle == 180:
            self.state = "Открыто"
        elif angle == 0:
            self.state = "Закрыто"
        else:
            self.state = "Промежуточное положение"

        self.send_angle(angle)
        self.ui.label_status.setText(
            f"Состояние: {self.state}"
        )

        self.save_data(
            f"Ручное управление: {self.state}, угол {angle}"
        )

    def open_blinds(self):
        self.ui.radio_manual.setChecked(True)
        self.ui.horizontalSlider.blockSignals(True)
        self.ui.horizontalSlider.setValue(180)
        self.ui.horizontalSlider.blockSignals(False)
        self.manual_control(180)

    def close_blinds(self):
        self.ui.radio_manual.setChecked(True)
        self.ui.horizontalSlider.blockSignals(True)
        self.ui.horizontalSlider.setValue(0)
        self.ui.horizontalSlider.blockSignals(False)
        self.manual_control(0)

    def change_mode(self, checked):
        if checked:
            self.last_event = None

            mode = (
                "Автоматический"
                if self.ui.radio_auto.isChecked()
                else "Ручной"
            )

            self.ui.label_status.setText(
                f"{mode} режим управления"
            )
            self.save_data(f"Включён {mode.lower()} режим")

    def load_tables(self):
        with sqlite3.connect("blinds.db") as db:
            measurements = db.execute("""
                SELECT created_at, light_level, angle, state
                FROM measurements ORDER BY id DESC
            """).fetchall()

            events = db.execute("""
                SELECT m.created_at, e.message
                FROM measurements m
                JOIN events e ON m.id=e.measurement_id
                ORDER BY e.id DESC
            """).fetchall()

        tables = [
            (self.ui.tableMeasurements, measurements,
             ["Дата и время", "Освещённость", "Угол", "Положение"]),
            (self.ui.tableEvents, events,
             ["Дата и время", "Событие"])
        ]

        for table, rows, headers in tables:
            table.setRowCount(len(rows))
            table.setColumnCount(len(headers))
            table.setHorizontalHeaderLabels(headers)

            for i, row in enumerate(rows):
                for j, value in enumerate(row):
                    table.setItem(
                        i, j, QTableWidgetItem(str(value))
                    )

    def clear_logs(self):
        with sqlite3.connect("blinds.db") as db:
            db.execute("DELETE FROM events")
            db.execute("DELETE FROM measurements")

        self.ui.tableEvents.setRowCount(0)
        self.ui.tableMeasurements.setRowCount(0)

    def closeEvent(self, event):
        self.timer.stop()
        self.serial_manager.close()
        event.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    sys.exit(app.exec())