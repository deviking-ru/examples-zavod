# tsd/inventory.py
"""Работа с инвентаризацией для TSD"""
import os
import logging
import base64
import io
import time
from PIL import Image
import nicegui as ng
import pandas as pd
from io import BytesIO
import glob
import config
import excel_handler

# --- Настройка логирования ---
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# --- ИМПОРТИРУЕМ ФУНКЦИЮ НАПРЯМУЮ ИЗ barcode_processor.py ---
# Это ключевое изменение: мы избегаем HTTP-запроса
try:
    import utils as utils
    logger.info("✅ Успешно импортирован модуль barcode_processor")
except ImportError as e:
    logger.error(f"❌ Не удалось импортировать barcode_processor: {e}")
    # Если импорт не удался, определяем заглушку
    class barcode_processor:
        @staticmethod
        async def process_image_bytes(image_data):
            return {"success": False, "message": "Модуль barcode_processor недоступен"}

logger = logging.getLogger(__name__)

def show_inventory():
    """Показать инвентаризацию"""
    global selected_file, inventory_dialog_ref, selected_inventory_file
    # Создаем диалог инвентаризации
    with ng.ui.dialog().classes('w-96') as dialog:
        inventory_dialog_ref = dialog
        with ng.ui.card().classes('w-full'):
            # Заголовок инвентаризации
            ng.ui.label('Инвентаризация').classes('text-xl font-bold mb-4 text-center')
            # Получаем список файлов
            files = get_inventory_files()
            # Список файлов с возможностью выбора
            with ng.ui.column().classes('w-full mb-4'):
                if files:
                    ng.ui.label('Выберите файл:').classes('font-bold mb-2')
                    # Создаем radio buttons для файлов
                    file_options = {f: f for f in files}
                    # Устанавливаем ранее выбранный файл, если он есть в списке
                    default_value = config.selected_inventory_file if config.selected_inventory_file in files else files[0]
                    file_radio = ng.ui.radio(options=file_options, 
                                           value=default_value,
                                           on_change=lambda e: setattr(config, 'selected_inventory_file', e.value)).classes('w-full')
                else:
                    ng.ui.label('Нет загруженных файлов').classes('text-gray-500 italic')
            # Кнопки управления файлами (горизонтально в ряд с увеличенными промежутками)
            with ng.ui.row().classes('w-full justify-center gap-6 mb-4'):  # Увеличил gap до 6
                # Кнопка загрузки с иконкой
                with ng.ui.button(on_click=show_upload_dialog).classes('w-12 h-12'):
                    ng.ui.icon('upload').classes('text-xl')
                    ng.ui.tooltip('Загрузить файл')
                # Кнопка выгрузки с иконкой
                with ng.ui.button(on_click=lambda: show_export_dialog()).classes('w-12 h-12'):
                    ng.ui.icon('download').classes('text-xl')
                    ng.ui.tooltip('Выгрузить файл')
                # Кнопка удаления с иконкой (активна только если файл выбран)
                def delete_selected():
                    if config.selected_inventory_file:
                        confirm_delete_file(config.selected_inventory_file)
                with ng.ui.button(on_click=delete_selected).classes('w-12 h-12'):
                    ng.ui.icon('delete').classes('text-xl')
                    ng.ui.tooltip('Удалить файл')
            # Кнопка закрытия
            ng.ui.button('Закрыть', on_click=dialog.close).classes('w-full')
    dialog.open()

def show_upload_dialog():
    """Показать диалог загрузки файла"""
    with ng.ui.dialog().classes('w-96') as dialog:
        with ng.ui.card().classes('w-full'):
            ng.ui.label('Загрузка Инв.ведомости').classes('text-xl font-bold mb-4 text-center')
            # Компонент загрузки файла
            upload = ng.ui.upload(on_upload=handle_file_upload).classes('w-full mb-4')
            upload.props('accept=.xlsx,.xls')
            upload.props('label="Выберите файл Excel (.xlsx)"')
            ng.ui.button('Закрыть', on_click=dialog.close).classes('w-full')
    dialog.open()


def show_export_dialog():
    """Показать диалог выгрузки выбранного файла"""
    # Проверяем, выбран ли файл для выгрузки
    if not config.selected_inventory_file:
        ng.ui.notify('❌ Выберите файл для выгрузки', 
                     type='negative', 
                     position='top-right')
        return

    try:
        # --- ПОДХОД С ДИАЛОГОМ И КНОПКОЙ (исправленная версия) ---
        # Формируем URL к нашему API-эндпоинту
        download_url = f"/api/download-inventory/{config.selected_inventory_file}"
        
        logger.info(f"Открываем диалог выгрузки для файла: {config.selected_inventory_file}")

        # Создаем диалог с кнопкой загрузки
        with ng.ui.dialog().classes('w-96') as export_dialog:
            with ng.ui.card().classes('w-full p-4'):
                ng.ui.label('Выгрузка файла').classes('text-xl font-bold mb-2 text-center')
                ng.ui.label(f'Файл: {config.selected_inventory_file}').classes('mb-4 text-center')
                
                # --- Кнопка загрузки (исправленная) ---
                # on_click должен быть функцией, которая вызывает JS
                def on_download_click():
                    # Эта функция будет выполнена при клике
                    # Она вызывает ng.ui.run_javascript для выполнения кода в браузере
                    js_code = f"window.location.href='{download_url}';"
                    ng.ui.run_javascript(js_code)
                    # Опционально: можно сразу закрыть диалог после клика
                    # export_dialog.close() 
                
                download_button = ng.ui.button(
                    'Скачать файл', 
                    on_click=on_download_click, # Передаем саму функцию, а не строку
                    color='positive' # Зеленая кнопка
                ).classes('w-full mb-4')
                
                # Кнопка закрытия диалога
                ng.ui.button('Закрыть', on_click=export_dialog.close).classes('w-full')
        
        export_dialog.open()
        logger.info(f"Диалог выгрузки для файла '{config.selected_inventory_file}' открыт.")

    except Exception as e:
        logger.error(f"Ошибка открытия диалога выгрузки файла: {e}", exc_info=True)
        ng.ui.notify(f'❌ Ошибка открытия диалога выгрузки: {str(e)}', 
                     type='negative', 
                     position='top-right')


def get_inventory_files():
    """Получает список файлов инвентаризационных ведомостей из папки data"""
    try:
        data_dir = os.path.join(os.path.dirname(__file__), 'data')
        if not os.path.exists(data_dir):
            return []
        # Ищем все Excel файлы
        xlsx_files = glob.glob(os.path.join(data_dir, "*.xlsx"))
        xls_files = glob.glob(os.path.join(data_dir, "*.xls"))
        all_files = xlsx_files + xls_files
        # Получаем только имена файлов
        file_names = [os.path.basename(f) for f in all_files]
        return sorted(file_names)
    except Exception as e:
        logger.error(f"Ошибка при получении списка файлов: {e}")
        return []

def delete_inventory_file(file_name):
    """Удаляет файл инвентаризационной ведомости"""
    try:
        data_dir = os.path.join(os.path.dirname(__file__), 'data')
        file_path = os.path.join(data_dir, file_name)
        if os.path.exists(file_path):
            os.remove(file_path)
            logger.info(f"Файл удален: {file_path}")
            return True
        else:
            logger.warning(f"Файл не найден для удаления: {file_path}")
            return False
    except Exception as e:
        logger.error(f"Ошибка при удалении файла: {e}")
        return False

def confirm_delete_file(file_name):
    """Показывает диалог подтверждения удаления файла"""
    with ng.ui.dialog() as dialog:
        with ng.ui.card().classes('w-full'):
            ng.ui.label(f'Удалить файл "{file_name}"?').classes('text-xl font-bold mb-4 text-center')
            ng.ui.label('Это действие нельзя отменить.').classes('mb-4 text-center')
            with ng.ui.row().classes('w-full justify-center gap-4'):
                ng.ui.button('Отмена', on_click=dialog.close).classes('w-32')
                ng.ui.button('Удалить', 
                           on_click=lambda: [dialog.close(), delete_file_confirmed(file_name)],
                           color='negative').classes('w-32')
    dialog.open()

def delete_file_confirmed(file_name):
    """Подтверждено удаление файла"""
    global selected_file, selected_inventory_file
    if delete_inventory_file(file_name):
        ng.ui.notify(f'✅ Файл "{file_name}" успешно удален',
                     type='positive',
                     position='top-right')
        selected_file = None
        # Если удалили текущий выбранный файл инвентаризации, сбрасываем выбор
        if config.selected_inventory_file == file_name:
            config.selected_inventory_file = None
        # Переоткрываем диалог инвентаризации для обновления списка
        global inventory_dialog_ref
        if inventory_dialog_ref:
            inventory_dialog_ref.close()
        show_inventory()
    else:
        ng.ui.notify(f'❌ Ошибка при удалении файла "{file_name}"',
                     type='negative',
                     position='top-right')

def handle_file_upload(event):
    """Обработка загрузки файла"""
    try:
        # Получаем загруженный файл
        file_name = event.name
        file_content = event.content.read()
        # Проверяем расширение файла
        if not file_name.endswith(('.xlsx', '.xls')):
            ng.ui.notify('❌ Неверный формат файла. Загрузите файл Excel (.xlsx)',
                         type='negative',
                         position='top-right')
            return
        # Проверяем содержимое файла
        if not is_inventory_file(file_content):
            ng.ui.notify('❌ Файл не является инвентаризационной ведомостью. Проверьте содержимое файла.',
                         type='negative',
                         position='top-right')
            return
        # Проверяем, существует ли уже файл с таким именем
        if file_exists(file_name):
            ng.ui.notify(f'⚠️ Файл "{file_name}" уже существует. Загрузка отменена.',
                         type='warning',
                         position='top-right')
            return
        # Сохраняем файл в папку data
        if save_inventory_file(file_content, file_name):
            ng.ui.notify(f'✅ Файл {file_name} успешно загружен и сохранен как инвентаризационная ведомость',
                         type='positive',
                         position='top-right')
            # Обновляем список файлов через переоткрытие диалога
            global inventory_dialog_ref
            if inventory_dialog_ref:
                inventory_dialog_ref.close()
            show_inventory()
        else:
            ng.ui.notify(f'✅ Файл {file_name} загружен, но не удалось сохранить. Проверьте права доступа к папке data.',
                         type='warning',
                         position='top-right')
    except Exception as e:
        ng.ui.notify(f'❌ Ошибка загрузки файла: {str(e)}',
                     type='negative',
                     position='top-right')

def is_inventory_file(file_content):
    """Проверяет, является ли файл инвентаризационной ведомостью"""
    try:
        # Создаем BytesIO объект из содержимого файла
        excel_file = BytesIO(file_content)
        # Читаем первый лист Excel файла
        df = pd.read_excel(excel_file, sheet_name=0, header=None, nrows=2)
        # Проверяем, что во второй строке первого столбца содержится слово "Номенклатура"
        if len(df) >= 2 and len(df.columns) >= 1:
            cell_value = str(df.iloc[1, 0]).strip().lower()
            return 'номенклатура' in cell_value
        return False
    except Exception as e:
        print(f"Ошибка при проверке файла: {e}")
        return False

def save_inventory_file(file_content, file_name):
    """Сохраняет инвентаризационную ведомость в папку data"""
    try:
        # Создаем папку data если её нет
        data_dir = os.path.join(os.path.dirname(__file__), 'data')
        os.makedirs(data_dir, exist_ok=True)
        # Создаем путь к файлу
        file_path = os.path.join(data_dir, file_name)
        # Сохраняем файл
        with open(file_path, 'wb') as f:
            f.write(file_content)
        logger.info(f"Файл сохранен: {file_path}")
        return True
    except Exception as e:
        logger.error(f"Ошибка при сохранении файла: {e}")
        return False

def file_exists(file_name):
    """Проверяет, существует ли файл с таким именем в папке data"""
    try:
        data_dir = os.path.join(os.path.dirname(__file__), 'data')
        file_path = os.path.join(data_dir, file_name)
        return os.path.exists(file_path)
    except Exception as e:
        logger.error(f"Ошибка при проверке существования файла: {e}")
        return False

# --- ОБНОВЛЕННАЯ ФУНКЦИЯ process_inventory_scan ---
async def process_inventory_scan(image_data_url: str):
    """Обработка сканирования в режиме инвентаризации"""
    global last_scan_result
    try:
        logger.info(f"Начало обработки изображения в режиме инвентаризации, файл: {config.selected_inventory_file}")
        
        # Конвертируем data URL в изображение
        if not image_data_url:
            raise ValueError("Пустые данные изображения")
        if ',' in image_data_url:
            header, encoded = image_data_url.split(',', 1)
            logger.info(f"Заголовок данных: {header[:50]}...")
            image_data = base64.b64decode(encoded)
        else:
            image_data = base64.b64decode(image_data_url)
        logger.info(f"Размер декодированных данных: {len(image_data)} байт")
        if len(image_data) == 0:
            raise ValueError("Пустое изображение")
            
        # Создаем PIL Image
        image = Image.open(io.BytesIO(image_data))
        config.last_captured_image = image
        logger.info(f"📥 Получено изображение: {image.size}, режим: {image.mode}")
        
        # --- ИЗМЕНЕНО: Прямой вызов функции из barcode_processor, а не HTTP-запрос ---
        logger.info("Вызов barcode_processor.process_image_bytes напрямую")
        # Так как process_image_bytes асинхронная, используем await
        result = await utils.process_image_bytes(image_data)
        
        logger.info(f"📨 Получен результат от функции: {result}")

        if result.get("success"):
            barcode_value = result['barcode']
            barcode_type = result.get('type', 'Неизвестно')
            
            # В режиме инвентаризации проверяем наличие в файле
            if config.selected_inventory_file:
                # Используем существующую функцию из excel_handler для поиска
                success, message = excel_handler.find_barcode_in_inventory(barcode_value, config.selected_inventory_file)
                if success:
                    # Успешный поиск - сохраняем данные и показываем диалог ввода веса
                    config.last_inventory_scan_data["barcode"] = barcode_value
                    config.last_inventory_scan_data["file_name"] = config.selected_inventory_file
                    config.last_inventory_scan_data["metal_type"] = config.current_metal_type
                    logger.info(f"🎉 УСПЕХ: Штрихкод '{barcode_value}' найден в файле '{config.selected_inventory_file}'. Открываем диалог ввода веса.")
                    
                    # Открываем диалог ввода веса
                    show_weight_input_dialog()
                    
                    # Возвращаем промежуточный результат
                    new_result = f"✅ [{time.strftime('%H:%M:%S')}] Найден штрихкод: {barcode_value} ({barcode_type})\nФайл: {config.selected_inventory_file}\nТип металла: {config.current_metal_type}\nОжидание ввода веса..."
                    last_scan_result = new_result
                    return new_result
                else:
                    # Штрихкод не найден в файле
                    result_text = f"🔍 [{time.strftime('%H:%M:%S')}] Штрихкод не найден в файле: {message}\nФайл: {config.selected_inventory_file}"
                    logger.info(f"ℹ️ НЕ НАЙДЕН В ФАЙЛЕ: {message} в файле '{config.selected_inventory_file}'")
                    last_scan_result = result_text 
                    return result_text
            else:
                # Если файл не выбран, просто показываем результат
                new_result = f"✅ [{time.strftime('%H:%M:%S')}] Найден штрихкод: {barcode_value} ({barcode_type})"
                logger.info(f"🎉 УСПЕХ: Распознан штрихкод '{barcode_value}', но файл инвентаризации не выбран")
                last_scan_result = new_result
                return new_result
        else:
            message = result.get('message', 'Неизвестная ошибка')
            result_text = f"🔍 [{time.strftime('%H:%M:%S')}] Штрихкод не найден: {message}\nФайл: {config.selected_inventory_file}"
            logger.info(f"ℹ️ НЕ НАЙДЕН: {message} в файле '{config.selected_inventory_file}'")
            last_scan_result = result_text 
            return result_text
            
    except Exception as e:
        error_msg = f"❌ [{time.strftime('%H:%M:%S')}] Ошибка обработки: {type(e).__name__}: {str(e)}\nФайл: {config.selected_inventory_file}"
        logger.error(f"Ошибка в process_inventory_scan: {e}", exc_info=True)
        last_scan_result = error_msg
        return error_msg
# --- КОНЕЦ ОБНОВЛЕННОЙ ФУНКЦИИ ---

def process_manual_inventory_scan(barcode_value: str):
    """Обработка ручного ввода штрихкода в режиме инвентаризации"""
    global last_scan_result
    try:
        logger.info(f"Начало обработки ручного ввода в режиме инвентаризации, файл: {config.selected_inventory_file}, код: {barcode_value}")
        
        if not config.selected_inventory_file:
            error_msg = f"❌ [{time.strftime('%H:%M:%S')}] Режим инвентаризации: выберите файл инвентаризации"
            logger.error("Файл инвентаризации не выбран")
            last_scan_result = error_msg
            return error_msg
            
        if not barcode_value:
            error_msg = f"❌ [{time.strftime('%H:%M:%S')}] Режим инвентаризации: введите штрихкод"
            logger.error("Пустой штрихкод")
            last_scan_result = error_msg
            return error_msg

        # Используем существующую функцию из excel_handler для поиска
        success, message = excel_handler.find_barcode_in_inventory(barcode_value, config.selected_inventory_file)
        
        if success:
            # Успешный поиск - сохраняем данные и показываем диалог ввода веса
            config.last_inventory_scan_data["barcode"] = barcode_value
            config.last_inventory_scan_data["file_name"] = config.selected_inventory_file
            config.last_inventory_scan_data["metal_type"] = config.current_metal_type
            
            logger.info(f"🎉 УСПЕХ: Штрихкод '{barcode_value}' найден в файле '{config.selected_inventory_file}'. Открываем диалог ввода веса.")
            
            # Открываем диалог ввода веса
            show_weight_input_dialog()
            
            # Возвращаем промежуточный результат
            new_result = f"✅ [{time.strftime('%H:%M:%S')}] Найден штрихкод: {barcode_value} (MANUAL)\nФайл: {config.selected_inventory_file}\nТип металла: {config.current_metal_type}\nОжидание ввода веса..."
            last_scan_result = new_result
            return new_result
        else:
            # Штрихкод не найден или ошибка
            result_text = f"🔍 [{time.strftime('%H:%M:%S')}] Штрихкод не найден: {message}\nФайл: {config.selected_inventory_file}"
            logger.info(f"ℹ️ НЕ НАЙДЕН: {message} в файле '{config.selected_inventory_file}'")
            last_scan_result = result_text 
            return result_text
            
    except Exception as e:
        error_msg = f"❌ [{time.strftime('%H:%M:%S')}] Ошибка обработки ручного ввода: {type(e).__name__}: {str(e)}\nФайл: {config.selected_inventory_file}"
        logger.error(f"Ошибка в process_manual_inventory_scan: {e}", exc_info=True)
        last_scan_result = error_msg
        return error_msg

def show_weight_input_dialog():
    """Показать диалог ввода веса после успешного сканирования в режиме инвентаризации"""
    with ng.ui.dialog().classes('w-80') as dialog:
        with ng.ui.card().classes('w-full'):
            ng.ui.label('Ввод веса рулона').classes('text-xl font-bold mb-4 text-center')
            
            # Отображение информации о сканированном коде
            barcode = config.last_inventory_scan_data.get("barcode", "Неизвестно")
            file_name = config.last_inventory_scan_data.get("file_name", "Неизвестно")
            metal_type = config.last_inventory_scan_data.get("metal_type", "Неизвестно")
            
            ng.ui.label(f'Штрихкод: {barcode}').classes('mb-1')
            ng.ui.label(f'Файл: {file_name}').classes('mb-1')
            ng.ui.label(f'Тип металла: {metal_type}').classes('mb-4')
            
            # Поле ввода веса с циферблатом
            weight_input = ng.ui.input('Вес (кг)').classes('w-full mb-4').props('type=number step=0.001')
            
            # Циферблат для ввода веса
            with ng.ui.grid(columns=3).classes('gap-2 mb-4'):
                for i in range(1, 10):
                    ng.ui.button(str(i), on_click=lambda i=i: update_weight_input(weight_input, str(i))).classes('w-16 h-12')
                ng.ui.button('0', on_click=lambda: update_weight_input(weight_input, '0')).classes('w-16 h-12')
                ng.ui.button('.', on_click=lambda: update_weight_input(weight_input, '.')).classes('w-16 h-12')
                ng.ui.button('⌫', on_click=lambda: update_weight_input(weight_input, 'backspace')).classes('w-16 h-12 bg-red-500 text-white')
            
            # Кнопки Ввод и Отмена
            with ng.ui.row().classes('w-full justify-center gap-4'):
                ng.ui.button('Ввод', on_click=lambda: [dialog.close(), process_weight_input(weight_input.value)]).classes('w-24')
                ng.ui.button('Отмена', on_click=dialog.close).classes('w-24')
    dialog.open()

def update_weight_input(input_element, value):
    """Обновить значение поля ввода веса"""
    current_value = input_element.value or ""
    if value == 'backspace':
        new_value = current_value[:-1]
    else:
        # Простая проверка на допустимые символы
        if value == '.' and '.' in current_value:
            return # Не добавляем вторую точку
        new_value = current_value + value
    input_element.set_value(new_value)

def process_weight_input(weight_str: str):
    """Обработка введенного веса и обновление файла инвентаризации"""
    global last_scan_result
    
    # Получаем данные из временного хранилища
    barcode = config.last_inventory_scan_data.get("barcode")
    file_name = config.last_inventory_scan_data.get("file_name")
    metal_type = config.last_inventory_scan_data.get("metal_type")
    
    # Очищаем временное хранилище
    config.last_inventory_scan_data["barcode"] = None
    config.last_inventory_scan_data["file_name"] = None
    config.last_inventory_scan_data["metal_type"] = None
    
    if not barcode or not file_name:
        error_msg = "❌ Ошибка: Нет данных о последнем сканировании"
        ng.ui.notify(error_msg, type='negative', position='top-right')
        last_scan_result = error_msg
        return
        
    try:
        # Проверяем и конвертируем вес
        weight_str = weight_str.strip()
        if not weight_str:
            raise ValueError("Вес не введен")
            
        weight_kg = float(weight_str)
        if weight_kg <= 0:
            raise ValueError("Вес должен быть положительным числом")
            
        logger.info(f"📥 Введен вес: {weight_kg} кг для штрихкода {barcode}")
        
        # Вызываем функцию обновления файла инвентаризации
        success, message = excel_handler.update_inventory_with_weight(barcode, weight_kg, file_name, metal_type)
        
        if success:
            # Успешное обновление
            success_msg = f"✅ [{time.strftime('%H:%M:%S')}] {message}"
            logger.info(success_msg)
            ng.ui.notify(success_msg, type='positive', position='top-right')
            last_scan_result = success_msg
        else:
            # Ошибка обновления
            error_msg = f"❌ [{time.strftime('%H:%M:%S')}] {message}"
            logger.error(error_msg)
            ng.ui.notify(error_msg, type='negative', position='top-right')
            last_scan_result = error_msg
            
    except ValueError as ve:
        error_msg = f"❌ [{time.strftime('%H:%M:%S')}] Ошибка ввода веса: {ve}"
        logger.error(error_msg)
        ng.ui.notify(error_msg, type='negative', position='top-right')
        last_scan_result = error_msg
    except Exception as e:
        error_msg = f"❌ [{time.strftime('%H:%M:%S')}] Ошибка обработки веса: {type(e).__name__}: {str(e)}"
        logger.error(error_msg, exc_info=True)
        ng.ui.notify(error_msg, type='negative', position='top-right')
        last_scan_result = error_msg
