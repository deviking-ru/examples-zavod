FROM python:3.11-slim

# Установка системных зависимостей
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        gcc \
        python3-dev \
        libgl1 \
        ffmpeg \
        libx11-6 \
        libjpeg-dev \
        zlib1g-dev \
        build-essential && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

RUN pip install flet --upgrade

# Копируем зависимости
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копируем приложение
COPY exams/exams_app /app
COPY assets /app/assets

EXPOSE 7770

CMD ["python", "app.py"]