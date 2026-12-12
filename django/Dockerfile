# Используем официальный образ Python slim
FROM python:3.11-slim

# Установка переменной окружения для правильной работы pip
# и добавление пользовательских скриптов в PATH
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app

# Установка рабочей директории
WORKDIR /app

# Копирование requirements.txt и установка зависимостей Python
# Это делается до копирования всего кода для лучшего кэширования слоев
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# --- КРИТИЧЕСКАЯ ЧАСТЬ ДЛЯ РАБОТЫ С django-environ ---
# Копируем .env файл ДО запуска любых команд manage.py
# Это необходимо, чтобы collectstatic мог получить SECRET_KEY и другие переменные
COPY .env .

# Копируем остальные файлы проекта
COPY . .

# Сборка статических файлов
# Теперь .env доступен, и django-environ сможет загрузить SECRET_KEY
RUN python manage.py collectstatic --noinput --verbosity 0

# Открытие порта, который будет использовать приложение
EXPOSE 8000

# Запуск приложения с помощью Gunicorn
# В production рекомендуется использовать более сложную команду с настройками воркеров
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "2", "config.wsgi:application"]
