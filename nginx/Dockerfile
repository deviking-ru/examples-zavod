FROM nginx:latest

# Копируем конфиг
COPY nginx.conf /etc/nginx/nginx.conf

# Копируем статику и сертификаты (если нужно)
COPY html /usr/share/nginx/html

# Открытие портов
EXPOSE 80 443