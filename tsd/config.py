# tsd/config.py
"""Конфигурация приложения TSD"""
import os
import logging
from dotenv import load_dotenv
# --- Загрузка переменных окружения ---
load_dotenv()
# --- Настройка логирования ---
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# --- Глобальное состояние ---
last_scan_result = ""
last_captured_image = None
selected_file = None
inventory_dialog_ref = None
current_mode = "Обычный"
selected_inventory_file = None
current_metal_type = "Роллик"

# --- Коэффициенты для типов металла ---
METAL_COEFFICIENTS = {
    "Роллик": 1.25,
    "Штрипс - 156": 0.156,
    "Штрипс - 312": 0.312,
    "Штрип - 417": 0.417,
    "Штрипс - 625": 0.625
}

last_inventory_scan_data = {
    "barcode": None,
    "file_name": None,
    "metal_type": None
}

# --- Функции изменения состояния ---
def change_mode(mode):
    """Изменение текущего режима"""
    global current_mode
    current_mode = mode
    logger.info(f'✅ Режим изменен на: {mode}')

def change_metal_type(metal_type):
    """Изменение текущего типа металла"""
    global current_metal_type
    current_metal_type = metal_type
    logger.info(f'✅ Тип металла изменен на: {metal_type}')

def change_inventory_file(file_name):
    """Изменение текущего файла инвентаризации"""
    global selected_inventory_file
    selected_inventory_file = file_name
    logger.info(f'✅ Файл инвентаризации изменен на: {file_name}')