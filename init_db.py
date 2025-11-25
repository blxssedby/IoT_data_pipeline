# init_db.py
import sqlite3
import os

def init_database():
    # Удаляем старую базу если есть
    if os.path.exists('sensor_data.db'):
        os.remove('sensor_data.db')
        print("🗑️ Старая база данных удалена")
    
    # Создаем новую базу
    conn = sqlite3.connect('sensor_data.db')
    cursor = conn.cursor()

    # Создаем таблицу
    cursor.execute('''
        CREATE TABLE sensor_readings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            device_id TEXT NOT NULL,
            value_temperature REAL NOT NULL,
            value_humidity REAL NOT NULL,
            received_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Добавляем тестовую запись для проверки
    cursor.execute('''
        INSERT INTO sensor_readings (device_id, value_temperature, value_humidity)
        VALUES ('TEST_DEVICE', 25.5, 60.0)
    ''')

    conn.commit()
    conn.close()
    print("✅ База данных и таблица созданы успешно!")
    print("📊 Добавлена тестовая запись")

    # Проверяем что таблица создалась
    conn = sqlite3.connect('sensor_data.db')
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='sensor_readings'")
    table_exists = cursor.fetchone()
    conn.close()
    
    if table_exists:
        print("✅ Таблица 'sensor_readings' существует!")
    else:
        print("❌ Таблица не создалась!")

if __name__ == "__main__":
    init_database()