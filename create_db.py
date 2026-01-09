"""
Скрипт для создания базы данных auth_system
"""
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
import sys

# Настройки подключения к PostgreSQL
DB_CONFIG = {
    'host': 'localhost',
    'user': 'postgres',
    'password': 'postgres',  # Замените на ваш пароль PostgreSQL
    'port': '5432'
}

def create_database():
    """Создает базу данных auth_system"""
    try:
        # Подключение к PostgreSQL (без указания базы данных)
        print("Подключение к PostgreSQL...")
        conn = psycopg2.connect(
            host=DB_CONFIG['host'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password'],
            port=DB_CONFIG['port']
        )
        
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = conn.cursor()
        
        # Проверка существования базы данных
        cursor.execute("SELECT 1 FROM pg_database WHERE datname = 'auth_system'")
        exists = cursor.fetchone()
        
        if exists:
            print("База данных 'auth_system' уже существует!")
        else:
            # Создание базы данных
            cursor.execute("CREATE DATABASE auth_system;")
            print("✓ База данных 'auth_system' успешно создана!")
        
        cursor.close()
        conn.close()
        return True
        
    except psycopg2.OperationalError as e:
        print(f"Ошибка подключения к PostgreSQL: {e}")
        print("\nПроверьте:")
        print("1. Запущен ли сервер PostgreSQL")
        print("2. Правильность пароля в файле create_db.py")
        print("3. Правильность хоста и порта")
        return False
    except psycopg2.errors.DuplicateDatabase:
        print("База данных 'auth_system' уже существует!")
        return True
    except Exception as e:
        print(f"Произошла ошибка: {e}")
        return False

if __name__ == "__main__":
    print("=" * 50)
    print("Создание базы данных auth_system")
    print("=" * 50)
    
    # Запрос пароля, если не указан
    if DB_CONFIG['password'] == 'postgres':
        password = input("Введите пароль PostgreSQL (или нажмите Enter для 'postgres'): ").strip()
        if password:
            DB_CONFIG['password'] = password
    
    success = create_database()
    
    if success:
        print("\n" + "=" * 50)
        print("Готово! Теперь выполните:")
        print("  python manage.py makemigrations")
        print("  python manage.py migrate")
        print("  python manage.py load_initial_data")
        print("=" * 50)
    else:
        sys.exit(1)
