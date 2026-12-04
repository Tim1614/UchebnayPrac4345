import sys
import sqlite3
from PySide6.QtWidgets import QApplication, QMainWindow, QTableWidgetItem
from PySide6.QtUiTools import QUiLoader
from PySide6.QtCore import QFile, QIODevice


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        loader = QUiLoader()
        file = QFile('PraktikaTim.ui')
        file.open(QIODevice.ReadOnly)
        self.ui = loader.load(file)
        file.close()

        self.load_events_from_db()
        self.load_measurements_from_db()

        self.ui.show()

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