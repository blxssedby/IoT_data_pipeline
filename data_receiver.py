# data_receiver.py
import socket
import sqlite3
import time
import os

HOST = '0.0.0.0'
PORT = 8888

def check_database():
    """Проверяет существование базы данных и таблицы"""
    try:
        conn = sqlite3.connect('sensor_data.db')
        cursor = conn.cursor()
        cursor.execute("SELECT 1 FROM sensor_readings LIMIT 1")
        conn.close()
        return True
    except:
        return False

def save_to_db(device_id, temp, hum):
    """Сохраняет полученные данные в базу SQLite."""
    try:
        conn = sqlite3.connect('sensor_data.db')
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO sensor_readings (device_id, value_temperature, value_humidity)
            VALUES (?, ?, ?)
        ''', (device_id, temp, hum))
        conn.commit()
        conn.close()
        print(f"💾 Сохранено: {device_id}, {temp}°C, {hum}%")
        return True
    except Exception as e:
        print(f"❌ Ошибка сохранения в БД: {e}")
        return False

def get_local_ip():
    """Автоматически определяет IP адрес компьютера"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "не удалось определить"

def start_server():
    """Запускает сервер для приема данных от микроконтроллера."""
    
    # Проверяем базу данных
    if not check_database():
        print("❌ База данных не найдена! Сначала запустите init_db.py")
        return
    
    local_ip = get_local_ip()
    print("=" * 50)
    print("🚀 ЗАПУСК СЕРВЕРА ПРИЕМА ДАННЫХ")
    print("=" * 50)
    print(f"📡 Локальный IP компьютера: {local_ip}")
    print(f"👂 Прослушиваем порт: {PORT}")
    print("⏳ Ожидаем данные от микроконтроллера...")
    print("=" * 50)
    
    try:
        # Создаем сокет
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)  # Разрешаем переиспользование порта
            s.bind((HOST, PORT))
            s.listen()
            
            while True:
                try:
                    # Принимаем входящее соединение
                    conn, addr = s.accept()
                    with conn:
                        print(f"🔗 Подключение установлено от: {addr}")
                        data = conn.recv(1024).decode('utf-8').strip()
                        
                        if not data:
                            continue
                        
                        print(f"📨 Получены сырые данные: {data}")
                        
                        # Парсим данные
                        try:
                            parts = data.split(',')
                            if len(parts) == 3:
                                device_id = parts[0]
                                temperature = float(parts[1])
                                humidity = float(parts[2])
                                
                                # Сохраняем в базу
                                if save_to_db(device_id, temperature, humidity):
                                    print("✅ Обработка данных завершена")
                                else:
                                    print("❌ Ошибка при сохранении данных")
                            else:
                                print(f"❌ Неверный формат данных: {data}")
                        except ValueError as e:
                            print(f"❌ Ошибка парсинга данных: {e}")
                        
                        print("-" * 30)
                            
                except KeyboardInterrupt:
                    print("\n🛑 Сервер остановлен пользователем")
                    break
                except Exception as e:
                    print(f"❌ Ошибка соединения: {e}")
                    continue
                    
    except OSError as e:
        if "10048" in str(e):
            print(f"❌ Порт {PORT} уже занят!")
            print("🔧 Закройте другие программы использующие порт 8888")
            print("💡 Или перезапустите VS Code")
        else:
            print(f"❌ Ошибка сервера: {e}")
    except Exception as e:
        print(f"❌ Неожиданная ошибка: {e}")

if __name__ == "__main__":
    start_server()