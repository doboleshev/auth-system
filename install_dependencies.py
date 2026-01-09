"""
Скрипт для установки зависимостей проекта.
Решает проблему с psycopg2-binary и Python 3.13.
"""
import subprocess
import sys
import os

def run_command(command, description):
    """Выполняет команду и выводит результат."""
    print(f"\n{'='*60}")
    print(f"{description}")
    print(f"{'='*60}")
    print(f"Выполняется: {command}")
    print()
    
    try:
        result = subprocess.run(
            command,
            shell=True,
            check=True,
            capture_output=True,
            text=True,
            encoding='utf-8',
            errors='ignore'
        )
        if result.stdout:
            print(result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print(f"ОШИБКА: {e}")
        if e.stdout:
            print(f"Вывод: {e.stdout}")
        if e.stderr:
            print(f"Ошибки: {e.stderr}")
        return False

def main():
    """Основная функция установки."""
    print("="*60)
    print("Установка зависимостей для auth_system_django_project")
    print("="*60)
    
    # Получаем путь к проекту
    project_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(project_dir)
    print(f"Рабочая директория: {project_dir}")
    
    # Обновляем pip
    if not run_command(f"{sys.executable} -m pip install --upgrade pip", 
                      "Обновление pip"):
        print("⚠ Предупреждение: Не удалось обновить pip, продолжаем...")
    
    # Пробуем установить psycopg2-binary последней версии
    print("\n" + "="*60)
    print("Попытка 1: Установка последней версии psycopg2-binary")
    print("="*60)
    
    if run_command(f"{sys.executable} -m pip install psycopg2-binary --no-cache-dir --upgrade",
                   "Установка psycopg2-binary"):
        print("✓ psycopg2-binary установлен успешно!")
    else:
        print("\n" + "="*60)
        print("Попытка 2: Установка psycopg2-binary без сборки из исходников")
        print("="*60)
        
        # Пробуем установить предварительно скомпилированную версию
        if not run_command(f"{sys.executable} -m pip install psycopg2-binary --only-binary :all:",
                          "Установка psycopg2-binary (только бинарные пакеты)"):
            print("\n" + "="*60)
            print("⚠ ВНИМАНИЕ: Не удалось установить psycopg2-binary")
            print("="*60)
            print("Возможные решения:")
            print("1. Установите PostgreSQL с официального сайта")
            print("2. Добавьте PostgreSQL bin в PATH")
            print("3. Используйте Python 3.11 или 3.12")
            print("4. См. файл INSTALL_TROUBLESHOOTING.md для подробностей")
            print("="*60)
            return False
    
    # Устанавливаем остальные зависимости
    print("\n" + "="*60)
    print("Установка остальных зависимостей")
    print("="*60)
    
    if run_command(f"{sys.executable} -m pip install -r requirements.txt",
                   "Установка зависимостей из requirements.txt"):
        print("\n" + "="*60)
        print("✓ Все зависимости установлены успешно!")
        print("="*60)
        return True
    else:
        print("\n" + "="*60)
        print("⚠ Ошибка при установке зависимостей")
        print("="*60)
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
