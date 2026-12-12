"""Точка входа в приложение Landing"""
import os
import sys
import logging
import time
from threading import Event
from dotenv import load_dotenv

# Добавляем корневую директорию в путь поиска модулей
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Загружаем переменные окружения
load_dotenv()

# Импортируем и запускаем основное приложение
from app import main_page  # Теперь импортируем из app.py
import nicegui as ng

# Глобальная переменная для сигнала остановки (опционально, если планируешь graceful shutdown)
stop_event = Event()

def signal_handler(sig, frame):
    """Обработчик сигнала SIGINT (Ctrl+C)"""
    print('\nПолучен сигнал остановки (SIGINT). Завершение работы...')
    stop_event.set()
    ng.ui.stop_server() # Попытка остановить сервер NiceGUI
    sys.exit(0)

def main_loop():
    """Основной цикл запуска приложения."""
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)
    # Импортируем signal ТОЛЬКО если ОС не Windows. Signal не работает в Windows потоками.
    import platform
    if platform.system() != "Windows":
        import signal
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)

    logger.info("--- СЛУШАТЕЛЬ ЗАПУСК LANDING (RomanLab) v1.1 (автоперезапуск) ---")

    while not stop_event.is_set(): # Цикл работает, пока не получен сигнал остановки
        try:
            logger.info("Подготовка к запуску интерфейса NiceGUI...")
            # Вызываем функцию, которая создаёт интерфейс
            main_page()

            logger.info("Запуск NiceGUI интерфейса на порту 5550...")

            # Запускаем NiceGUI ВНУТРИ цикла. Это важно.
            # reload=False критически важно, иначе autoreloader может мешать.
            ng.ui.run(
                host='0.0.0.0',
                port=5550,
                title='Автоматизация (ПБ) процессов - Умные решения',
                reload=False, # Обязательно False
                dark=False,
                # Добавим остановку по событию, если NiceGUI поддерживает
                # (NiceGUI >= 1.4.0)
                # shutdown_event=stop_event # Опционально, закомментируй, если версия старая
            )
            # Если ng.ui.run() завершается (что не должно происходить без ошибки или остановки),
            # выходим из цикла или перезапускаем. Предполагаем, что сервер остановлен намеренно.
            logger.info("Сервер NiceGUI остановлен (возможно, по команде).")
            break # Прерываем цикл, если NiceGUI завершился "мирно"

        except KeyboardInterrupt:
            # Обработка Ctrl+C
            logger.info("Получен KeyboardInterrupt. Завершение работы...")
            break # Прерываем цикл
        except SystemExit:
            # Обработка sys.exit()
            logger.info("Получен SystemExit. Завершение работы...")
            break # Прерываем цикл
        except Exception as e:
            # Любая другая ошибка
            logger.error(f"Ошибка в работе приложения: {e}", exc_info=True)
            logger.info("Перезапуск приложения через 5 секунд...")
            time.sleep(5) # Ждём перед перезапуском
            # ПЕРЕД перезапуском важно очистить состояние NiceGUI, если такое возможно.
            # NiceGUI не всегда корректно перезапускается в одном и том же процессе.
            # Попробуем остановить сервер, если он ещё запущен.
            # ng.ui.stop_server() # Попробуй раскомментировать, если NiceGUI >= 1.4.0
            # ui.clear() # Это не остановит сервер, но очистит UI сессии, если они остались.
            # Для надёжности лучше перезапускать процесс, а не внутренние части.
            # Но в рамках одного скрипта, мы просто продолжим цикл.
            # Убедимся, что нет других активных сессий, которые могут мешать.
            # В идеале, для production, использовать gunicorn с настройками worker и т.д.
            # Но для автоперезапуска в dev/standalone - этого достаточно.
        finally:
            # Попытка "очистить" ресурсы NiceGUI перед повторным запуском.
            # Это не гарантирует полную очистку, но может помочь.
            # ui.clear() # Не влияет на запущенный сервер.
            # ng.ui.stop_server() # Попробуем остановить, если ещё не остановлен.
            # pass
            # NOTE: ВАЖНО: NiceGUI может не всегда корректно "перезапускаться" внутри одного Python-процесса.
            # Если проблема сохраняется, то стоит использовать внешний watchdog-скрипт или
            # перезапуск процесса через bash/bat-скрипт, а не Python-цикл.
            # Но для большинства случаев, такой цикл помогает.
            pass

    logger.info("--- ЗАВЕРШЕНИЕ LANDING (автоперезапуск) ---")

if __name__ == "__main__":
    main_loop()