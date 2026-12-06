
import sqlite3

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

    cursor.execute('''
        INSERT OR IGNORE INTO settings
        (id, threshold_low, threshold_high)
        VALUES (1, 340, 680)
    ''')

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

    conn.commit()
    conn.close()
    print('База данных готова к работе.')

if __name__ == '__main__':
    create_and_fill_db()
