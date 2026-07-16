#!/usr/bin/env python3
"""
Стартовый скрипт для проекта Language Learning.
Запускает сервер Flask для чтения книг с возможностью hover-перевода слов.
"""

import subprocess
import sys
import os

def run():
    print("Запуск сервера Language Learning Project...")
    try:
        from app import app
        app.run(host='0.0.0.0', port=5000, debug=True)
    except ImportError:
        print("Ошибка: не найден app.py. Проверьте структуру проекта.")
        sys.exit(1)
    except Exception as e:
        print(f"Ошибка при запуске приложения: {e}")
        sys.exit(1)

if __name__ == '__main__':
    run()
