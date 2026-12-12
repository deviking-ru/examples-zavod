# utils/monitoring.py
import threading
import time
import flet as ft
from utils.icons_width import get_icon  # Импортируем функцию получения иконки
import logging  # Импортируем модуль логирования

active_sessions = {}  # Глобальная структура для отслеживания активных сессий
stop_flag = False  # Глобальный флаг остановки мониторинга

# Настройка логирования
logging.basicConfig(level=logging.DEBUG)
log = logging.getLogger(__name__)

def stop_monitoring(session_id):
    global active_sessions
    log.info(f"Остановка мониторинга для session_id: {session_id}")
    active_sessions.pop(session_id, None)

def start_monitoring(kulman, page, canvas, session_id):
    """
    Функция для старта мониторинга изменения размеров окна и отображения подходящей иконки.

    Аргументы:
      - kulman: объект класса Kulman.
      - page: объект страницы (ft.Page), на которой происходит обработка событий.
      - canvas: объект канваса (GridCanvas), используемый для дополнительных нужд.
      - session_id: уникальный идентификатор сессии.
    """
    log.info(f"Запущен мониторинг изменения размеров окна для session_id: {session_id}.")
    active_sessions[session_id] = True  # Начинаем мониторинг для конкретной сессии

    def check_sizes():
        global stop_flag
        session_active = active_sessions.get(session_id, False)

        if not session_active or stop_flag:
            log.info(f"Мониторинг прекращён для session_id: {session_id}.")
            return

        current_width = page.width

        # Инициализируем last_width, если его нет
        if not hasattr(page, 'last_width'):
            page.last_width = None

        if current_width != page.last_width:
            log.info(f"Размер окна изменился: {current_width}.")
            page.last_width = current_width
            page.narrow_screen = current_width <= 600
            log.info(f"narrow_screen: {page.narrow_screen}")

            # Обновляем иконку в контейнере
            kulman.set_icon()

        timer = threading.Timer(0.5, check_sizes)
        timer.daemon = True
        timer.start()

    check_sizes()