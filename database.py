import sqlite3
import random
from datetime import datetime

def create_and_fill_db():
    conn = sqlite3.connect('blinds.db')
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS settings (
            id INTEGER PRIMARY KEY,
            threshold_low INTEGER,
            threshold_high INTEGER
        )
    ''')
    cursor.execute(
        'INSERT OR IGNORE INTO settings (id, threshold_low, threshold_high) VALUES (1, 340, 680)'
    )

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS measurements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT,
            light_level INTEGER,
            angle INTEGER,
            state TEXT
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            measurement_id INTEGER,
            message TEXT
        )
    ''')

    cursor.execute('SELECT threshold_low, threshold_high FROM settings WHERE id = 1')
    threshold_low, threshold_high = cursor.fetchone()

    for _ in range(40):
        light_level = random.randint(0, 1023)

        if light_level < threshold_low:
            state = 'открыто'
            angle = 180
            message = 'Низкая освещённость — жалюзи открыты'
        elif light_level < threshold_high:
            state = 'промежуточное'
            angle = 90
            message = 'Средняя освещённость — промежуточное положение'
        else:
            state = 'закрыто'
            angle = 0
            message = 'Высокая освещённость — жалюзи закрыты'

        created_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        cursor.execute(
            'INSERT INTO measurements (created_at, light_level, angle, state) VALUES (?, ?, ?, ?)',
            (created_at, light_level, angle, state)
        )
        measurement_id = cursor.lastrowid

        cursor.execute(
            'INSERT INTO events (measurement_id, message) VALUES (?, ?)',
            (measurement_id, message)
        )

    conn.commit()

    cursor.execute('SELECT COUNT(*) FROM measurements')
    count_meas = cursor.fetchone()[0]
    cursor.execute('SELECT COUNT(*) FROM events')
    count_events = cursor.fetchone()[0]
    print(f'Измерений: {count_meas}, Событий: {count_events}')

    print('\nПоследние 5 событий:')
    cursor.execute('''
        SELECT m.id, m.light_level, e.message
        FROM measurements m
        JOIN events e ON m.id = e.measurement_id
        ORDER BY m.id DESC LIMIT 5
    ''')
    for row in cursor.fetchall():
        print(f'id: {row[0]} | Освещённость: {row[1]} | Событие: {row[2]}')

    conn.close()


if __name__ == '__main__':
    create_and_fill_db()