import sys
import sqlite3
import random
from PySide6.QtWidgets import QApplication, QMainWindow, QTableWidgetItem
from PySide6.QtUiTools import QUiLoader
from PySide6.QtCore import QFile, QIODevice, QTimer


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        loader = QUiLoader()
        file = QFile('PraktikaTim.ui')
        file.open(QIODevice.ReadOnly)
        self.ui = loader.load(file)
        file.close()

        self.ui.radio_manual.setChecked(True)
        self.ui.radio_auto.setChecked(False)

        self.ui.button_open.clicked.connect(self.open_blinds)
        self.ui.button_close.clicked.connect(self.close_blinds)
        self.ui.btnClear.clicked.connect(self.clear_logs)

        self.generate_random_light()

        self.timer = QTimer()
        self.timer.timeout.connect(self.generate_random_light)
        self.timer.start(2000)

        self.load_events_from_db()
        self.load_measurements_from_db()

        self.ui.show()

    def generate_random_light(self):
        light = random.randint(0, 1023)
        self.ui.label_light.setText(f"Освещённость: {light}")

        if self.ui.radio_auto.isChecked():
            if light < 340:
                self.ui.horizontalSlider.setValue(180)
                self.ui.label_status.setText("Состояние: Открыто")
            elif light < 680:
                self.ui.horizontalSlider.setValue(90)
                self.ui.label_status.setText("Состояние: Промежуточное положение")
            else:
                self.ui.horizontalSlider.setValue(0)
                self.ui.label_status.setText("Состояние: Закрыто")

    def open_blinds(self):
        self.ui.horizontalSlider.setValue(180)
        self.ui.label_status.setText("Состояние: Открыто")

    def close_blinds(self):
        self.ui.horizontalSlider.setValue(0)
        self.ui.label_status.setText("Состояние: Закрыто")

    def clear_logs(self):
        conn = sqlite3.connect('blinds.db')
        cursor = conn.cursor()
        cursor.execute('DELETE FROM measurements')
        cursor.execute('DELETE FROM events')
        conn.commit()
        conn.close()

        self.ui.tableEvents.setRowCount(0)
        self.ui.tableMeasurements.setRowCount(0)

    def load_events_from_db(self):
        conn = sqlite3.connect('blinds.db')
        cursor = conn.cursor()
        cursor.execute('''
            SELECT m.created_at, e.message
            FROM measurements m
            JOIN events e ON m.id = e.measurement_id
            ORDER BY m.id DESC
        ''')
        rows = cursor.fetchall()

        table = self.ui.tableEvents
        table.setRowCount(len(rows))
        table.setColumnCount(2)
        table.setHorizontalHeaderLabels(['Дата и время', 'Событие'])
        table.setColumnWidth(0, 150)
        table.setColumnWidth(1, 400)

        for i, (created_at, message) in enumerate(rows):
            table.setItem(i, 0, QTableWidgetItem(created_at))
            table.setItem(i, 1, QTableWidgetItem(message))
        conn.close()

    def load_measurements_from_db(self):
        conn = sqlite3.connect('blinds.db')
        cursor = conn.cursor()
        cursor.execute('''
            SELECT created_at, light_level, angle, state
            FROM measurements
            ORDER BY id DESC
        ''')
        rows = cursor.fetchall()

        table = self.ui.tableMeasurements
        table.setRowCount(len(rows))
        table.setColumnCount(4)
        table.setHorizontalHeaderLabels(['Дата и время', 'Освещённость', 'Угол', 'Положение'])

        for i, (created_at, light_level, angle, state) in enumerate(rows):
            table.setItem(i, 0, QTableWidgetItem(created_at))
            table.setItem(i, 1, QTableWidgetItem(str(light_level)))
            table.setItem(i, 2, QTableWidgetItem(str(angle)))
            table.setItem(i, 3, QTableWidgetItem(state))
        conn.close()


if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = MainWindow()
    sys.exit(app.exec())
