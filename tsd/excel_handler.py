# tsd/excel_handler.py
"""Обработчик Excel файлов для инвентаризации"""
import os
import logging
import pandas as pd
from io import BytesIO
import config

logger = logging.getLogger(__name__)


def find_barcode_in_inventory(barcode_value: str, inventory_file_name: str) -> tuple:
    """
    Поиск штрихкода во второй колонке выбранного Excel файла
    Args:
        barcode_value (str): Значение штрихкода для поиска
        inventory_file_name (str): Имя файла инвентаризации
    Returns:
        tuple: (результат_поиска, сообщение)
    """
    try:
        logger.info(f"🔍 Поиск штрихкод в файле {inventory_file_name}")
        logger.info(f"📊 Ищем штрихкод: '{barcode_value}'")
        
        # Форматируем штрихкод для поиска (убираем ведущие нули)
        formatted_barcode = str(barcode_value).lstrip('0')
        logger.info(f"🔢 Форматированный штрихкод для поиска: '{formatted_barcode}' (без ведущих нулей)")
        
        # Путь к файлу инвентаризации
        data_dir = os.path.join(os.path.dirname(__file__), 'data')
        file_path = os.path.join(data_dir, inventory_file_name)
        
        # Проверяем существование файла
        if not os.path.exists(file_path):
            error_msg = f"❌ Файл инвентаризации '{inventory_file_name}' не найден"
            logger.error(error_msg)
            return False, error_msg
        
        # Читаем Excel файл
        try:
            df = pd.read_excel(file_path, sheet_name=0)  # Читаем первый лист
            logger.info(f"📚 Загружен файл инвентаризации: {df.shape[0]} строк, {df.shape[1]} столбцов")
        except Exception as e:
            error_msg = f"❌ Ошибка чтения Excel файла '{inventory_file_name}': {str(e)}"
            logger.error(error_msg)
            return False, error_msg
        
        # Проверяем, что в файле есть хотя бы 2 столбца
        if len(df.columns) < 2:
            error_msg = f"❌ Файл '{inventory_file_name}' должен содержать минимум 2 столбца"
            logger.error(error_msg)
            return False, error_msg
        
        # Получаем вторую колонку (индекс 1)
        if len(df.columns) > 1:
            second_column = df.iloc[:, 1]  # Вторая колонка
            logger.info(f"📊 Анализ второй колонки: {len(second_column)} значений")
        else:
            error_msg = f"❌ Файл '{inventory_file_name}' не содержит второй колонки"
            logger.error(error_msg)
            return False, error_msg
        
        # Ищем штрихкод во второй колонке
        found_positions = []
        
        for index, value in second_column.items():
            if pd.notna(value):  # Проверяем, что значение не NaN
                try:
                    # Преобразуем значение в строку и убираем ведущие нули
                    str_value = str(value).strip()
                    if str_value.isdigit():
                        formatted_value = str_value.lstrip('0')
                    else:
                        formatted_value = str_value
                    
                    logger.debug(f"Проверка значения [{index}]: '{str_value}' -> '{formatted_value}'")
                    
                    # Сравниваем без ведущих нулей
                    if formatted_value == formatted_barcode:
                        # Нашли совпадение! Получаем информацию из строки
                        row_data = df.iloc[index]
                        logger.info(f"🎯 Найдено совпадение в строке {index}: {row_data.tolist()}")
                        found_positions.append({
                            'row_index': index,
                            'row_data': row_data.to_dict()
                        })
                        
                except Exception as e:
                    logger.warning(f"Ошибка обработки значения в строке {index}: {e}")
                    continue
        
        # Возвращаем результат
        if found_positions:
            count = len(found_positions)
            if count == 1:
                position = found_positions[0]
                row_index = position['row_index']
                row_data = position['row_data']
                success_msg = f"✅ Штрихкод {barcode_value} найден в файле '{inventory_file_name}' на строке {row_index + 1}"
                logger.info(success_msg)
                return True, success_msg
            else:
                positions_str = ", ".join([str(pos['row_index'] + 1) for pos in found_positions])
                warning_msg = f"⚠️ Штрихкод {barcode_value} найден в файле '{inventory_file_name}' в {count} местах: строки {positions_str}"
                logger.warning(warning_msg)
                return True, warning_msg
        else:
            not_found_msg = f"🔍 Штрихкод {barcode_value} НЕ НАЙДЕН в файле '{inventory_file_name}'"
            logger.info(not_found_msg)
            return False, not_found_msg
            
    except Exception as e:
        error_msg = f"❌ Ошибка поиска штрихкода в инвентаризационной ведомости: {str(e)}"
        logger.error(error_msg, exc_info=True)
        return False, error_msg
    
def get_inventory_file_info(inventory_file_name: str) -> dict:
    """
    Получает информацию о файле инвентаризации
    
    Args:
        inventory_file_name (str): Имя файла инвентаризации
        
    Returns:
        dict: Информация о файле
    """
    try:
        logger.info(f"ℹ️ Получение информации о файле {inventory_file_name}")
        
        # Путь к файлу инвентаризации
        data_dir = os.path.join(os.path.dirname(__file__), 'data')
        file_path = os.path.join(data_dir, inventory_file_name)
        
        # Проверяем существование файла
        if not os.path.exists(file_path):
            return {
                'exists': False,
                'rows': 0,
                'columns': 0,
                'error': f"Файл '{inventory_file_name}' не найден"
            }
        
        # Читаем Excel файл
        df = pd.read_excel(file_path, sheet_name=0)  # Читаем первый лист
        
        return {
            'exists': True,
            'rows': len(df),
            'columns': len(df.columns),
            'filename': inventory_file_name,
            'path': file_path
        }
        
    except Exception as e:
        logger.error(f"Ошибка получения информации о файле: {e}", exc_info=True)
        return {
            'exists': False,
            'rows': 0,
            'columns': 0,
            'error': str(e)
        }

def validate_inventory_file_format(file_path: str) -> bool:
    """
    Проверяет, является ли файл корректной инвентаризационной ведомостью
    
    Args:
        file_path (str): Путь к файлу
        
    Returns:
        bool: True если файл корректен, False если нет
    """
    try:
        # Читаем первый лист Excel файла
        df = pd.read_excel(file_path, sheet_name=0, header=None, nrows=2)
        
        # Проверяем, что во второй строке первого столбца содержится слово "Номенклатура"
        if len(df) >= 2 and len(df.columns) >= 1:
            cell_value = str(df.iloc[1, 0]).strip().lower()
            return 'номенклатура' in cell_value
            
        return False
        
    except Exception as e:
        logger.error(f"Ошибка проверки формата файла: {e}")
        return False

def list_inventory_files() -> list:
    """
    Получает список файлов инвентаризационных ведомостей из папки data
    
    Returns:
        list: Список имен файлов
    """
    try:
        data_dir = os.path.join(os.path.dirname(__file__), 'data')
        if not os.path.exists(data_dir):
            return []
        
        # Ищем все Excel файлы
        xlsx_files = [f for f in os.listdir(data_dir) if f.endswith('.xlsx')]
        xls_files = [f for f in os.listdir(data_dir) if f.endswith('.xls')]
        all_files = xlsx_files + xls_files
        
        return sorted(all_files)
        
    except Exception as e:
        logger.error(f"Ошибка получения списка файлов: {e}")
        return []

def update_inventory_with_weight(barcode_value: str, weight_kg: float, inventory_file_name: str, metal_type: str) -> tuple:
    """
    Обновляет файл инвентаризации: записывает рассчитанную площадь и введённый вес.
    Также добавляет заголовок "Новый вес" во вторую строку 9-го столбца, если его ещё нет.
    Args:
        barcode_value (str): Значение штрихкода.
        weight_kg (float): Вес в килограммах.
        inventory_file_name (str): Имя файла инвентаризации.
        metal_type (str): Тип металла для получения коэффициента.
    Returns:
        tuple: (успех, сообщение)
    """
    try:
        logger.info(f"Начало обновления файла инвентаризации '{inventory_file_name}' для штрихкода '{barcode_value}' с весом {weight_kg} кг")
        
        # Получаем коэффициент для типа металла из конфигурации
        coefficient = config.METAL_COEFFICIENTS.get(metal_type, 1.0)
        logger.info(f"Используемый коэффициент для типа '{metal_type}': {coefficient}")
        
        # Рассчитываем количество металла в квадратных метрах
        # Количество металла = масса (наш вес в кг) / 0.4 * 7.85 * коэффициент
        metal_area_sqm = weight_kg / 0.4 * 7.85 * coefficient
        logger.info(f"Рассчитанная площадь металла: {metal_area_sqm:.4f} м²")
        
        # Путь к файлу инвентаризации
        data_dir = os.path.join(os.path.dirname(__file__), 'data')
        file_path = os.path.join(data_dir, inventory_file_name)
        
        # Проверяем существование файла
        if not os.path.exists(file_path):
            error_msg = f"❌ Файл инвентаризации '{inventory_file_name}' не найден для обновления"
            logger.error(error_msg)
            return False, error_msg

        # Читаем Excel файл
        try:
            # Читаем с `header=None`, чтобы вручную управлять заголовками
            df = pd.read_excel(file_path, sheet_name=0, header=None) 
            logger.info(f"📚 Загружен файл инвентаризации для обновления: {df.shape[0]} строк, {df.shape[1]} столбцов")
        except Exception as e:
            error_msg = f"❌ Ошибка чтения Excel файла '{inventory_file_name}' для обновления: {str(e)}"
            logger.error(error_msg)
            return False, error_msg

        # Проверяем, что в файле есть как минимум 2 строки (для заголовков) и 9 столбцов
        if len(df) < 2:
             # Если меньше 2 строк, добавим недостающие
             rows_to_add = 2 - len(df)
             for _ in range(rows_to_add):
                 df.loc[len(df)] = [None] * len(df.columns) if len(df.columns) > 0 else [None] * 9
             logger.info(f"Добавлено {rows_to_add} пустых строк для размещения заголовков.")

        if len(df.columns) < 9:
            # Если меньше 9 столбцов, добавим недостающие
            cols_to_add = 9 - len(df.columns)
            for _ in range(cols_to_add):
                df[len(df.columns)] = None
            logger.info(f"Добавлено {cols_to_add} пустых столбцов.")

        # --- Добавление/проверка заголовка ---
        # Проверяем значение в строке 1 (индекс 1), столбце 8 (индекс 8)
        current_header_value = df.iat[1, 8] if pd.notna(df.iat[1, 8]) else ""
        if str(current_header_value).strip() != "Новый вес":
            df.iat[1, 8] = "Новый вес"
            logger.info("✅ Обновлён заголовок 9-го столбца (строка 2) на 'Новый вес'")
        else:
             logger.debug("✅ Заголовок 9-го столбца (строка 2) уже установлен как 'Новый вес'")

        # Форматируем штрихкод для поиска (убираем ведущие нули)
        formatted_barcode = str(barcode_value).lstrip('0')
        logger.info(f"🔢 Форматированный штрихкод для поиска: '{formatted_barcode}' (без ведущих нулей)")
        
        # Получаем вторую колонку (индекс 1) для поиска штрихкода, начиная с 3-й строки (индекс 2)
        if len(df.columns) > 1:
            # Ищем в данных, пропустив первые 2 строки заголовков
            second_column_data = df.iloc[2:, 1] 
            logger.info(f"📊 Анализ второй колонки (данные) для поиска штрихкода: {len(second_column_data)} значений")
        else:
            error_msg = f"❌ Файл '{inventory_file_name}' не содержит второй колонки"
            logger.error(error_msg)
            return False, error_msg

        # Ищем штрихкод во второй колонке (данные) и получаем индекс строки в оригинальном df
        row_index_to_update = None
        for index, value in second_column_data.items(): # index теперь относится к оригинальному df
            if pd.notna(value): # Проверяем, что значение не NaN
                try:
                    # Преобразуем значение в строку и убираем ведущие нули
                    str_value = str(value).strip()
                    if str_value.isdigit():
                        formatted_value = str_value.lstrip('0')
                    else:
                        formatted_value = str_value
                    # Сравниваем без ведущих нулей
                    if formatted_value == formatted_barcode:
                        row_index_to_update = index
                        logger.info(f"🎯 Найдено совпадение штрихкода в строке {index} (номер в Excel: {index + 1}) для обновления")
                        break # Найдя первую запись, прекращаем поиск
                except Exception as e:
                    logger.warning(f"Ошибка обработки значения в строке {index} при поиске для обновления: {e}")
                    continue

        if row_index_to_update is None:
            error_msg = f"❌ Штрихкод {barcode_value} не найден в файле '{inventory_file_name}' для обновления"
            logger.error(error_msg)
            return False, error_msg

        # Обновляем 8-й столбец (индекс 7) - "Остаток текущий"
        df.iat[row_index_to_update, 7] = metal_area_sqm
        logger.info(f"✅ Обновлен столбец 'Остаток текущий' (индекс 7) в строке {row_index_to_update} значением {metal_area_sqm:.4f}")

        # Обновляем 9-й столбец (индекс 8) - записываем введённый вес
        df.iat[row_index_to_update, 8] = weight_kg
        logger.info(f"✅ Обновлен столбец 'Новый вес' (индекс 8) в строке {row_index_to_update} значением {weight_kg} кг")

        # Сохраняем изменения в файл
        try:
            # Используем engine='openpyxl' для сохранения .xlsx файлов
            # Сохраняем без заголовков, так как мы работаем с DataFrame без них
            df.to_excel(file_path, index=False, header=False, engine='openpyxl') 
            logger.info(f"💾 Файл инвентаризации '{inventory_file_name}' успешно обновлен и сохранен")
            success_msg = f"✅ Файл '{inventory_file_name}' обновлен: штрихкод {barcode_value}, вес {weight_kg} кг, площадь {metal_area_sqm:.4f} м²"
            return True, success_msg
        except Exception as e:
            error_msg = f"❌ Ошибка сохранения обновленного файла '{inventory_file_name}': {str(e)}"
            logger.error(error_msg, exc_info=True)
            return False, error_msg

    except Exception as e:
        error_msg = f"❌ Ошибка обновления файла инвентаризации: {str(e)}"
        logger.error(error_msg, exc_info=True)
        return False, error_msg

# --- Экспорт функций ---
__all__ = [
    'update_inventory_with_weight',
    'find_barcode_in_inventory',
    'get_inventory_file_info',
    'validate_inventory_file_format',
    'list_inventory_files'
]
