#!/usr/bin/env bash

# Запуск проекта Language Learning
# Использование: ./start.sh

echo "Запуск Language Learning Project..."
echo "Проверка зависимостей..."

# Устанавливаем зависимости
python -m pip install -q -r requirements.txt

# Запускаем сервер
echo "Запуск сервера на http://localhost:5000"
echo "Для остановки нажмите Ctrl+C"
python app.py
