"""Вспомогательные функции для TSD"""
import os
import logging
import base64
import io
from PIL import Image, ImageEnhance
import nicegui as ng
from pyzbar import pyzbar

logger = logging.getLogger(__name__)

def update_result_display(result_elem):
    """Обновляет результат в интерфейсе"""
    global last_scan_result
    if last_scan_result:
        result_elem.set_value(last_scan_result)
        ng.ui.notify('✅ Результат обновлен!', type='positive', position='top-right')
    else:
        result_elem.set_value("🔍 Нет результатов для отображения.")
        ng.ui.notify('⚠️ Нет результатов для отображения.', type='info', position='top-right')

def show_last_image(image_element):
    """Показ последнего захваченного изображения"""
    global last_captured_image
    if last_captured_image:
        buffered = io.BytesIO()
        last_captured_image.save(buffered, format="JPEG", quality=80)
        img_str = base64.b64encode(buffered.getvalue()).decode()
        image_element.set_source(f"image/jpeg;base64,{img_str}")
        image_element.set_visibility(True)
        ng.ui.notify('🖼️ Изображение загружено', type='positive', position='top-right')
    else:
        ng.ui.notify('❌ Нет захваченных изображений', type='warning', position='top-right')

def preprocess_image_for_barcode(image: Image.Image) -> Image.Image:
    """
    Применяет предварительную обработку к изображению 
    для улучшения распознавания штрихкодов.
    """
    logger.debug("Начало предварительной обработки изображения.")
    if image.mode != 'L':
        grayscale_image = image.convert('L')
        logger.debug("Изображение конвертировано в оттенки серого.")
    else:
        grayscale_image = image
        logger.debug("Изображение уже в оттенках серого.")
    
    enhancer = ImageEnhance.Contrast(grayscale_image)
    contrast_image = enhancer.enhance(2.0)
    logger.debug("Контраст изображения повышен.")
    
    threshold = 128
    binary_image = contrast_image.point(lambda x: 0 if x < threshold else 255, '1')
    logger.debug("Изображение бинаризовано.")
    
    return binary_image

async def process_image_bytes(image_data: bytes) -> dict:
    """
    Асинхронно обрабатывает байты изображения и пытается распознать штрихкод.
    
    Args:
        image_data (bytes): Байты изображения.
        
    Returns:
        dict: Результат обработки 
              {'success': bool, 'barcode': str, 'type': str, 'message': str}.
    """
    try:
        logger.info(f"Начало обработки изображения, размер: {len(image_data)} байт")
        
        # Преобразуем байты в PIL Image
        original_image = Image.open(io.BytesIO(image_data))
        logger.info(f"Изображение открыто: {original_image.format}, размер: {original_image.size}")
        
        # --- ПОПЫТКА 1: Распознавание оригинального изображения ---
        logger.debug("Попытка 1: Распознавание оригинального изображения...")
        decoded_objects = pyzbar.decode(original_image)
        logger.info(f"Попытка 1: Найдено объектов: {len(decoded_objects)}")
        
        if not decoded_objects:
            # --- ПОПЫТКА 2: Распознавание предварительно обработанного изображения ---
            logger.debug("Попытка 1 не удалась. Применяем предварительную обработку...")
            processed_image = preprocess_image_for_barcode(original_image)
            logger.debug("Попытка 2: Распознавание обработанного изображения...")
            decoded_objects = pyzbar.decode(processed_image)
            logger.info(f"Попытка 2: Найдено объектов: {len(decoded_objects)}")

        if decoded_objects:
            barcode_data = decoded_objects[0]
            barcode_type = barcode_data.type
            barcode_value = barcode_data.data.decode("utf-8")
            logger.info(f"Распознан штрихкод: {barcode_type} - {barcode_value}")
            return {
                "success": True,
                "barcode": barcode_value,
                "type": barcode_type,
                "message": "Штрихкод успешно распознан"
            }
        else:
            logger.info("Штрихкоды не найдены на изображении ни в одной из попыток.")
            return {
                "success": False,
                "message": "Штрихкоды не найдены на изображении"
            }
            
    except Exception as e:
        logger.error(f"Ошибка при обработке изображения: {e}", exc_info=True)
        return {
            "success": False,
            "message": f"Ошибка обработки изображения: {str(e)}"
        }

        
# def preprocess_image_for_barcode(image: Image.Image) -> Image.Image:
#     """
#     Применяет различные методы предварительной обработки к изображению
#     для улучшения распознавания штрихкодов.
#     """
#     logger.debug("Начало предварительной обработки изображения.")
#     # 1. Конвертируем в оттенки серого, если изображение цветное
#     if image.mode != 'L':
#         grayscale_image = image.convert('L')
#         logger.debug("Изображение конвертировано в оттенки серого.")
#     else:
#         grayscale_image = image
#         logger.debug("Изображение уже в оттенках серого.")
#     # 2. Повышаем контраст
#     enhancer = ImageEnhance.Contrast(grayscale_image)
#     contrast_image = enhancer.enhance(2.0) # Повышаем контраст в 2 раза
#     logger.debug("Контраст изображения повышен.")
#     # 3. Применяем бинаризацию (черно-белое изображение)
#     # Метод thresholding
#     threshold = 128
#     binary_image = contrast_image.point(lambda x: 0 if x < threshold else 255, '1')
#     logger.debug("Изображение бинаризовано.")
#     # 4. Применяем фильтр для уменьшения шума (опционально)
#     # cleaned_image = binary_image.filter(ImageFilter.MedianFilter(size=3))
#     # logger.debug("Применен медианный фильтр для уменьшения шума.")
#     # return cleaned_image
#     return binary_image
        