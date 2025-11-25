# data_monitor.py
import sqlite3
import time
import os
from datetime import datetime

def show_current_data():
    """Показывает текущие данные в базе."""
    conn = sqlite3.connect('sensor_data.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT COUNT(*) as total_count,
               COUNT(DISTINCT device_id) as device_count,
               MAX(received_at) as last_record,
               AVG(value_temperature) as avg_temp,
               AVG(value_humidity) as avg_humidity
        FROM sensor_readings
    ''')
    stats = cursor.fetchone()
    
    cursor.execute('SELECT * FROM sensor_readings ORDER BY received_at DESC LIMIT 5')
    recent_data = cursor.fetchall()
    
    conn.close()
    
    # Очищаем консоль (работает в VS Code терминале)
    os.system('cls' if os.name == 'nt' else 'clear')
    
    print("="*60)
    print("📊 МОНИТОР ДАННЫХ С ДАТЧИКОВ В РЕАЛЬНОМ ВРЕМЕНИ")
    print("="*60)
    print(f"🕐 Время проверки: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"📈 Всего записей: {stats['total_count']}")
    print(f"📱 Устройств: {stats['device_count']}")
    print(f"🌡️ Средняя температура: {stats['avg_temp']:.1f}°C")
    print(f"💧 Средняя влажность: {stats['avg_humidity']:.1f}%")
    print(f"🕒 Последняя запись: {stats['last_record']}")
    print("-"*60)
    print("📋 ПОСЛЕДНИЕ 5 ЗАПИСЕЙ:")
    print("-"*60)
    
    if recent_data:
        for row in recent_data:
            print(f"🔹 {row['device_id']} | {row['value_temperature']}°C | {row['value_humidity']}% | {row['received_at']}")
    else:
        print("   Нет данных...")
    
    print("="*60)
    print("Для остановки нажмите Ctrl+C")

if __name__ == "__main__":
    print("🚀 ЗАПУСК МОНИТОРА ДАННЫХ...")
    try:
        while True:
            show_current_data()
            time.sleep(2)  # Обновляем каждые 2 секунды
    except KeyboardInterrupt:
        print("\n🛑 Монитор остановлен")