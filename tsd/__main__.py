# tsd/__main__.py
"""Точка входа в приложение TSD"""
import os
import sys
import logging
from dotenv import load_dotenv

# Добавляем корневую директорию в путь поиска модулей
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Загружаем переменные окружения
load_dotenv()

# Импортируем и запускаем основное приложение
from app import main_page
import nicegui as ng

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)
    
    logger.info("--- ЗАПУСК TSD (TERMINAL SBORA DANNYH) v2.0 ---")
    
    # Запускаем NiceGUI
    logger.info("Запуск NiceGUI интерфейса на порту 8001...")
    ng.ui.run(
        host='0.0.0.0',
        port=8005,
        title='Умный - ТСД',
        reload=False,
        dark=False
    )
    
    logger.info("--- ЗАВЕРШЕНИЕ TSD ---")