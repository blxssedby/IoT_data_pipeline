# data_sync.py
import sqlite3
import json
import time
import os
from datetime import datetime

def get_unsynced_data():
    """Извлекает все несинхронизированные данные из SQLite."""
    try:
        conn = sqlite3.connect('sensor_data.db')
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        # Проверяем существует ли таблица
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='sensor_readings'")
        if not cursor.fetchone():
            print("❌ Таблица 'sensor_readings' не существует!")
            return []
        
        cursor.execute('SELECT * FROM sensor_readings ORDER BY received_at')
        rows = cursor.fetchall()
        conn.close()
        
        data = [dict(row) for row in rows]
        return data
    except Exception as e:
        print(f"❌ Ошибка чтения из БД: {e}")
        return []

def save_to_files(data):
    """Сохраняет данные в JSON и CSV файлы (вместо RabbitMQ)."""
    try:
        # Создаем папку для экспорта если её нет
        os.makedirs('exported_data', exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Сохраняем в JSON
        json_filename = f'exported_data/sensor_data_{timestamp}.json'
        with open(json_filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False, default=str)
        
        # Сохраняем в CSV
        csv_filename = f'exported_data/sensor_data_{timestamp}.csv'
        with open(csv_filename, 'w', encoding='utf-8') as f:
            # Заголовок CSV
            f.write('id,device_id,value_temperature,value_humidity,received_at\n')
            # Данные
            for record in data:
                f.write(f"{record['id']},{record['device_id']},{record['value_temperature']},{record['value_humidity']},{record['received_at']}\n")
        
        print(f"💾 Данные экспортированы в файлы:")
        print(f"   📄 JSON: {json_filename}")
        print(f"   📊 CSV: {csv_filename}")
        print(f"   📊 Всего записей: {len(data)}")
        return True
        
    except Exception as e:
        print(f"❌ Ошибка экспорта в файлы: {e}")
        return False

def delete_synced_data(ids):
    """Удаляет из SQLite записи по их ID."""
    if not ids:
        return
    conn = sqlite3.connect('sensor_data.db')
    cursor = conn.cursor()
    
    placeholders = ','.join('?' * len(ids))
    cursor.execute(f'DELETE FROM sensor_readings WHERE id IN ({placeholders})', ids)
    
    conn.commit()
    conn.close()
    print(f"🗑️ Удалено записей из БД: {len(ids)}")

def sync():
    """Основная функция синхронизации."""
    print("\n" + "="*50)
    print("🔄 ЗАПУСК СИНХРОНИЗАЦИИ В ФАЙЛЫ")
    print("="*50)
    
    # 1. Получить данные из SQLite
    data = get_unsynced_data()
    if not data:
        print("ℹ️ Нет новых данных для синхронизации")
        return
    
    print(f"📊 Найдено записей для синхронизации: {len(data)}")
    
    # 2. Сохранить данные в файлы
    if save_to_files(data):
        # 3. Если сохранение успешно, удаляем записи
        ids = [record['id'] for record in data]
        delete_synced_data(ids)
        print("✅ Синхронизация завершена успешно!")
    else:
        print("❌ Синхронизация не удалась. Повтор через 10 секунд...")

def show_exported_files():
    """Показывает список экспортированных файлов."""
    if os.path.exists('exported_data'):
        files = os.listdir('exported_data')
        if files:
            print("\n📁 ЭКСПОРТИРОВАННЫЕ ФАЙЛЫ:")
            for file in files:
                print(f"   📄 {file}")
        else:
            print("\n📁 Папка exported_data пуста")
    else:
        print("\n📁 Папка exported_data не существует")

if __name__ == "__main__":
    print("🚀 СЕРВИС СИНХРОНИЗАЦИИ В ФАЙЛЫ ЗАПУЩЕН")
    print("💾 Данные сохраняются в JSON и CSV файлы")
    print("⏰ Интервал проверки: 10 секунд")
    print("Для остановки нажмите Ctrl+C")
    
    try:
        while True:
            sync()
            show_exported_files()
            time.sleep(10)
    except KeyboardInterrupt:
        print("\n🛑 Синхронизация остановлена пользователем")
        show_exported_files()