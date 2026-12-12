# tsd/app.py
"""Основное приложение TSD"""
import os
import logging
from PIL import Image
import nicegui as ng
from typing import Any
import sys
# Добавляем текущую директорию в путь поиска модулей
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
# Импортируем модули
import config
import camera
import scanner
import ui_components
import inventory

# --- Импорты для нового API ---
from fastapi import File, UploadFile, Request, HTTPException # Добавлен Request, HTTPException
from fastapi.responses import JSONResponse, FileResponse # Добавлен FileResponse
import io
# Импортируем наш новый модуль
import utils as utils

# --- Загрузка переменных окружения ---
from dotenv import load_dotenv
load_dotenv()

# --- Настройка логирования ---
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# --- Получаем экземпляр FastAPI от NiceGUI ---
# Это ключевой момент: мы добавляем маршруты в уже существующий FastAPI app
fastapi_app = ng.app # Доступ к внутреннему FastAPI приложения NiceGUI

# --- Маршруты API ---

@fastapi_app.get("/api/")
async def api_root():
    """Корневой маршрут API"""
    logger.info("Получен запрос к /api/ (health-check)")
    return {"message": "TSD Barcode Scanner API is running (integrated)"}

@fastapi_app.post("/api/scan-barcode/")
async def api_scan_barcode(file: UploadFile = File(...)):
    """
    Принимает изображение, пытается распознать штрихкод.
    Возвращает JSON с результатом.
    """
    logger.info(f"Получен файл: {file.filename}, тип: {file.content_type}")
    
    if not file.content_type.startswith("image/"):
        logger.warning(f"Неверный тип файла: {file.content_type}")
        return JSONResponse(
            status_code=400,
            content={"success": False, "message": "Файл должен быть изображением"}
        )
    
    try:
        contents = await file.read()
        # Используем наш общий процессор
        result = await utils.process_image_bytes(contents)
        return JSONResponse(status_code=200, content=result)
    except Exception as e:
        logger.error(f"Ошибка в эндпоинте API: {e}", exc_info=True)
        return JSONResponse(
            status_code=500,
            content={"success": False, "message": f"Внутренняя ошибка сервера: {str(e)}"}
        )

# --- НОВЫЙ ЭНДПОИНТ ДЛЯ ВЫГРУЗКИ ФАЙЛОВ ---
@fastapi_app.get("/api/download-inventory/{file_name:path}")
async def api_download_inventory_file(file_name: str, request: Request):
    """
    Отдает файл инвентаризации по имени.
    Доступен как: https://tsd.deviklab.ru/api/download-inventory/имя_файла.xlsx
    """
    client_ip = request.client.host if request.client else "Неизвестен"
    logger.info(f"[IP: {client_ip}] Запрос на выгрузку файла: {file_name}")

    # --- Защита от directory traversal ---
    if ".." in file_name or file_name.startswith(("/", "\\")):
        logger.warning(f"[IP: {client_ip}] Попытка directory traversal с именем файла: {file_name}")
        raise HTTPException(status_code=400, detail="Invalid file name")

    # --- Определяем путь к папке с данными ---
    current_dir = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(current_dir, "data")
    file_path = os.path.join(data_dir, file_name)

    logger.info(f"[IP: {client_ip}] Полный путь к файлу: {file_path}")

    # Проверяем существование файла
    if not os.path.exists(file_path):
        logger.error(f"[IP: {client_ip}] Файл не найден: {file_path}")
        raise HTTPException(status_code=404, detail="File not found")

    # Определяем MIME-тип
    media_type = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' # .xlsx по умолчанию
    if file_name.lower().endswith('.xls'):
        media_type = 'application/vnd.ms-excel'

    logger.info(f"[IP: {client_ip}] Выгрузка файла: {file_path} с MIME-типом: {media_type}")

    # Возвращаем FileResponse
    return FileResponse(
        path=file_path,
        filename=os.path.basename(file_name), # Имя файла при загрузке
        media_type=media_type,
    )
# --- КОНЕЦ НОВЫХ ЭНДПОИНТОВ ---

# --- Основное приложение NiceGUI ---
@ng.ui.page('/')
def main_page():
    """Главная страница приложения."""
    logger.info("main_page() вызвана")
    global current_mode
    # Добавляем JavaScript код в тело страницы
    camera.setup_camera()
    with ng.ui.column().classes('w-full max-w-6xl mx-auto p-2 gap-2 h-[calc(100vh-1rem)]'):
        # Заголовок приложения в самом верху (уменьшенный размер)
        with ng.ui.row().classes('items-center justify-center w-full mb-1'):
            ng.ui.label('📷 Умный - ТСД').classes('text-xl font-bold text-blue-600')
        # --- Центральная информационная панель ---
        # Эта панель содержит режим, файл и тип металла, расположенные по центру
        with ng.ui.column().classes('items-center justify-center w-full mb-2 p-2 bg-gray-100 rounded-lg'):
            # --- Режим ТСД (по центру) ---
            with ng.ui.row().classes('items-center justify-center w-full mb-2'):
                ng.ui.label('Режим:').classes('text-sm font-medium mr-2')
                mode_select = ng.ui.select(options=['Обычный', 'Инвентаризация', 'Подсчет деталей'], 
                                        value=config.current_mode,
                                        on_change=lambda e: config.change_mode(e.value)).classes('min-w-28 text-sm')
            # --- Информация о файле и типе металла (по центру, видна только в режиме инвентаризации) ---
            file_info_container = ng.ui.column().classes('items-center w-full')
            file_info_container.bind_visibility_from(config, 'current_mode', backward=lambda x: x == 'Инвентаризация')
            with file_info_container:
                # Выпадающий список файлов инвентаризации (по центру)
                with ng.ui.row().classes('items-center justify-center w-full mb-2'):
                    ng.ui.label('Файл:').classes('text-sm font-medium mr-2')
                    # Получаем список файлов
                    inventory_files = inventory.get_inventory_files()
                    if inventory_files:
                        # Создаем опции для выпадающего списка
                        file_options = {f: f for f in inventory_files}
                        # Устанавливаем значение по умолчанию
                        default_value = config.selected_inventory_file if config.selected_inventory_file in inventory_files else inventory_files[0]
                        file_select = ng.ui.select(
                            options=file_options,
                            value=default_value,
                            on_change=lambda e: setattr(config, 'selected_inventory_file', e.value)
                        ).classes('min-w-48 text-sm')
                    else:
                        # Если нет файлов, показываем пустой список
                        file_select = ng.ui.select(
                            options={'Нет файлов': 'Нет файлов'},
                            value='Нет файлов',
                            on_change=lambda e: None
                        ).classes('min-w-48 text-sm')
                # Выбор типа металла (по центру)
                with ng.ui.row().classes('items-center justify-center w-full'):
                    ng.ui.label('Тип металла:').classes('text-sm font-medium mr-2')
                    metal_type_select = ng.ui.select(
                        options=list(config.METAL_COEFFICIENTS.keys()), 
                        value=config.current_metal_type,
                        on_change=lambda e: config.change_metal_type(e.value)
                    ).classes('min-w-32 text-sm')
        # --- Конец центральной информационной панели ---
        # Верхняя панель с кнопкой "Штрихкод" слева и кнопкой "Меню" справа
        with ng.ui.row().classes('items-center justify-between w-full mb-1'):
            # Левая часть - кнопка "Штрихкод"
            barcode_button = ng.ui.button('Штрихкод', on_click=show_manual_input_dialog).classes('w-20 h-6 text-xs')
            # Правая часть - кнопка меню
            menu_button = ng.ui.button('Меню', on_click=ui_components.show_menu).classes('w-16 h-6 text-xs')
        # Контейнер для камеры с адаптивной высотой
        with open('templates/camera_component.html', 'r') as f:
            camera_html = f.read()
        camera_container = ng.ui.html(camera_html, sanitize=False).classes('w-full flex-grow cursor-pointer')
        camera_container.on('click', scanner.capture_and_scan)

def show_manual_input_dialog():
    """Показать диалог ручного ввода штрихкода"""
    with ng.ui.dialog().classes('w-80') as dialog:
        with ng.ui.card().classes('w-full'):
            ng.ui.label('Ручной ввод штрихкода').classes('text-xl font-bold mb-4 text-center')
            # Поле ввода с циферблатом
            input_field = ng.ui.input('Штрихкод').classes('w-full mb-4')
            # Циферблат
            with ng.ui.grid(columns=3).classes('gap-2 mb-4'):
                for i in range(1, 10):
                    ng.ui.button(str(i), on_click=lambda i=i: input_field.set_value(input_field.value + str(i))).classes('w-16 h-12')
                ng.ui.button('0', on_click=lambda: input_field.set_value(input_field.value + '0')).classes('w-16 h-12')
                ng.ui.button('⌫', on_click=lambda: input_field.set_value(input_field.value[:-1])).classes('w-16 h-12 bg-red-500 text-white')
            # Кнопки Ввод и Отмена
            with ng.ui.row().classes('w-full justify-center gap-4'):
                ng.ui.button('Ввод', on_click=lambda: [dialog.close(), process_manual_input(input_field.value)]).classes('w-24')
                ng.ui.button('Отмена', on_click=dialog.close).classes('w-24')
    dialog.open()

def process_manual_input(barcode_value: str):
    """Обработка ручного ввода штрихкода"""
    import time  # Импортируем модуль time
    if not barcode_value:
        ng.ui.notify('❌ Введите штрихкод', type='warning', position='top-right')
        return
    # В режиме инвентаризации используем специальную функцию для проверки в файле
    if config.current_mode == "Инвентаризация":
        if config.selected_inventory_file:
            # Используем новую функцию для обработки ручного ввода в режиме инвентаризации
            result_message = inventory.process_manual_inventory_scan(barcode_value)
            # Показываем уведомление с результатом
            if "✅" in result_message:  # Успешное сканирование
                ng.ui.notify(result_message, type='positive', position='top-right')
            else:  # Ошибка сканирования
                ng.ui.notify(result_message, type='negative', position='top-right')
        else:
            ng.ui.notify('❌ Режим инвентаризации: выберите файл инвентаризации', type='warning', position='top-right')
    else:
        # В обычном режиме просто показываем уведомление с введенным кодом
        new_result = f"✅ [{time.strftime('%H:%M:%S')}] Введен штрихкод: {barcode_value} (Вручную)"
        config.last_scan_result = new_result
        ng.ui.notify(new_result, type='positive', position='top-right')
