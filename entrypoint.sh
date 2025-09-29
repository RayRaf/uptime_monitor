#!/bin/bash
set -e

# Ожидание базы данных (если нужно, но для SQLite не обязательно)
# python manage.py wait_for_db

# Применение миграций
python manage.py migrate

# Сбор статических файлов
python manage.py collectstatic --noinput

# Запуск Gunicorn
exec gunicorn --bind 0.0.0.0:8000 uptime_monitor.wsgi:application