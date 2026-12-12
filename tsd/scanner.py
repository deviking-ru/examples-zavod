# tsd/scanner.py
"""Сканирование и обработка изображений для TSD"""
import logging
import base64
import io
import time
from urllib.parse import urlparse
import nicegui as ng
# from pyzbar import pyzbar
from PIL import Image, ImageEnhance
import config
import inventory
# Импортируем наш новый модуль
import utils as utils

logger = logging.getLogger(__name__)

async def process_captured_frame(image_data_url: str):
    """Обработка захваченного кадра"""
    global last_scan_result, last_captured_image
    try:
        logger.info(f"Начало обработки изображения, длина данных: {len(image_data_url) if image_data_url else 0}")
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

        # --- ИЗМЕНЕНО: Прямой вызов общего процессора ---
        logger.info("Вызов utils.process_image_bytes напрямую")
        result = await utils.process_image_bytes(image_data)
        logger.info(f"📨 Получен результат от процессора: {result}")

        if result.get("success"):
            barcode_value = result['barcode']
            barcode_type = result.get('type', 'Неизвестно')

            # --- НОВАЯ ЛОГИКА: Проверка URL в обычном режиме ---
            if config.current_mode == "Обычный":
                parsed_url = urlparse(barcode_value)
                # Проверяем, является ли штрихкод URL и начинается ли он с нужного адреса
                if parsed_url.scheme in ('http', 'https') and parsed_url.netloc == 'klmn.deviklab.ru':
                    logger.info(f"🔗 Обнаружен разрешенный URL: {barcode_value}")
                    # Переходим по URL в браузере без вопросов
                    ng.ui.run_javascript(f"window.open('{barcode_value}', '_blank');")
                    # Возвращаем сообщение об успешном открытии
                    new_result = f"✅ [{time.strftime('%H:%M:%S')}] Открыт URL: {barcode_value}"
                    logger.info(f"🎉 УСПЕХ: Открыт URL '{barcode_value}'")
                    config.last_scan_result = new_result
                    return new_result
                # Если URL не подходит, продолжаем как обычно

            new_result = f"✅ [{time.strftime('%H:%M:%S')}] Найден штрихкод: {barcode_value} ({barcode_type})"
            logger.info(f"🎉 УСПЕХ: Распознан штрихкод '{barcode_value}'")
            config.last_scan_result = new_result
            return new_result
        else:
            message = result.get('message', 'Неизвестная ошибка')
            result_text = f"🔍 [{time.strftime('%H:%M:%S')}] Штрихкод не найден: {message}"
            logger.info(f"ℹ️ НЕ НАЙДЕН: {message}")
            config.last_scan_result = result_text 
            return result_text

    except Exception as e:
        error_msg = f"❌ [{time.strftime('%H:%M:%S')}] Ошибка обработки: {type(e).__name__}: {str(e)}"
        logger.error(f"Ошибка в process_captured_frame: {e}", exc_info=True)
        config.last_scan_result = error_msg
        return error_msg

async def capture_and_scan():
    """Захват кадра и сканирование"""
    js_code = """
    if (typeof captureFrame === 'function') {
        try {
            const imageData = captureFrame();
            console.log('Captured image data length:', imageData ? imageData.length : 0);
            return imageData;
        } catch (error) {
            console.error('Capture error:', error);
            throw new Error('Ошибка захвата: ' + error.message);
        }
    } else {
        throw new Error('Камера не готова');
    }
    """
    try:
        image_data = await ng.ui.run_javascript(js_code, timeout=10.0)
        # Добавим отладочную информацию
        logger.info(f"Получены данные изображения: {type(image_data)}, длина: {len(str(image_data)) if image_data else 0}")
        if image_data and isinstance(image_data, str) and image_data.startswith('data:image'):
            # Проверяем режим работы
            if config.current_mode == "Инвентаризация":
                # Режим инвентаризации
                if config.selected_inventory_file:
                    # Работаем с файлом инвентаризации
                    result = await inventory.process_inventory_scan(image_data)
                    if "✅" in result:  # Успешное сканирование
                        ng.ui.notify(result, 
                                     type='positive',
                                     position='top-right',)
                    else:  # Ошибка сканирования
                        ng.ui.notify(result, 
                                     type='negative',
                                     position='top-right',
                                     )
                else:
                    ng.ui.notify('❌ Режим инвентаризации: выберите файл инвентаризации', 
                                type='warning', 
                                position='top-right')
                    return
            else:
                # Обычный режим
                # --- ИЗМЕНЕНО: Используем await для асинхронной функции ---
                result = await process_captured_frame(image_data)
                # Показываем уведомление с результатом
                # Уведомление теперь отправляется внутри process_captured_frame
                # в зависимости от типа результата (URL или штрихкод)
                if "✅" in result and "Открыт URL" not in result:  # Успешное сканирование штрихкода
                    ng.ui.notify(result, 
                                 type='positive',
                                 position='top-right',)
                elif "✅" in result and "Открыт URL" in result: # Успешное открытие URL
                    ng.ui.notify(result, 
                                 type='positive',
                                 position='top-right',)
                elif "🔍" in result: # Штрихкод не найден
                    ng.ui.notify(result, 
                                 type='info', # Используем info для "не найден"
                                 position='top-right',
                                 )
                else:  # Ошибка сканирования
                    ng.ui.notify(result, 
                                 type='negative',
                                 position='top-right',
                                 )

            # Перезапускаем камеру после сканирования
            await ng.ui.run_javascript("if (typeof ensureCameraRunning === 'function') ensureCameraRunning();", timeout=2.0)
        else:
            error_msg = f'❌ Ошибка захвата изображения: неверный формат данных ({type(image_data)})'
            logger.error(error_msg)
            if image_data:
                logger.error(f"Данные начинаются с: {str(image_data)[:100]}...")
            ng.ui.notify(error_msg, type='negative')
            # Перезапускаем камеру в случае ошибки
            await ng.ui.run_javascript("if (typeof startCamera === 'function') startCamera();", timeout=2.0)
    except Exception as e:
        logger.error(f"Ошибка захвата: {e}")
        ng.ui.notify(f'❌ Ошибка: {str(e)}', type='negative')
        # Перезапускаем камеру в случае ошибки
        await ng.ui.run_javascript("if (typeof startCamera === 'function') startCamera();", timeout=2.0)