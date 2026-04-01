#!/bin/bash

# Остановка предыдущих процессов
echo "Остановка запущенных процессов проекта..."
pkill -f "python3 app.py" || true

# Установка зависимостей, если необходимо
if [ -f "requirements.txt" ]; then
    pip3 install -r requirements.txt
fi

# Запуск приложения
echo "Запуск бэкенда и фронтенда..."
python3 app.py &

# Ждем старта сервера
sleep 2

# Открываем UI в браузере
echo "Открытие интерфейса в браузере..."
if command -v open > /dev/null; then
    open "http://localhost:5000"
elif command -v xdg-open > /dev/null; then
    xdg-open "http://localhost:5000"
elif command -v start > /dev/null; then
    start "http://localhost:5000"
fi
