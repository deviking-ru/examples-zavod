# views/properties_detal.py
import flet as ft
import json
import sqlite3
from .left_opacity_panel import LeftOpacityPanel
from core.config import settings
from core.detal import Detal
from utils.views import show_snackbar
from utils.views import center_content as utils_center_content  # Импортируем центрирование
from utils.core import create_uuid

DB_PATH = settings.DB_PATH

class PropertiesDetalPanel(LeftOpacityPanel):
    def __init__(self, page, on_close):
        super().__init__(on_close)
        self.page = page  # Сохраняем page как атрибут

        # Заголовок
        self.header = ft.Container(
            content=ft.Text("Свойства детали", size=24, weight=ft.FontWeight.BOLD),
            alignment=ft.alignment.center,
            padding=10,
        )

        # Основная область с прокруткой для содержимого свойств
        self.content_area = ft.ListView(
            expand=True,
            padding=ft.padding.all(10),
        )

        # Кнопки "Сохранить", "Копировать", "Новая", "Загрузить" (только иконки)
        self.save_button = ft.IconButton(
            icon=ft.Icons.SAVE,
            tooltip="Сохранить деталь",
            on_click=self._save_detal,
        )
        self.copy_button = ft.IconButton( # <-- Кнопка копирования (только иконка)
            icon=ft.Icons.COPY,
            tooltip="Копировать деталь",
            on_click=self._copy_detal,
        )
        self.new_button = ft.IconButton( # <-- НОВАЯ КНОПКА: Новая деталь (только иконка)
            icon=ft.Icons.ADD,
            tooltip="Создать новую деталь",
            on_click=self._new_detal,
        )
        self.load_button = ft.IconButton( # <-- Кнопка загрузки (только иконка)
            icon=ft.Icons.DOWNLOAD,
            tooltip="Загрузить деталь",
            on_click=self._load_detal,
        )
        self.action_buttons_row = ft.Row(
            controls=[
                self.new_button,  # <-- Добавляем кнопку новая деталь
                self.copy_button, # <-- Добавляем кнопку копировать
                self.save_button,
                self.load_button, # <-- Добавляем кнопку загрузки
            ],
            spacing=10,
            alignment=ft.MainAxisAlignment.CENTER, # Центрируем кнопки
        )
        self.action_buttons_container = ft.Container(
            content=self.action_buttons_row,
            padding=10,
        )

        # Подвал с кнопкой "Закрыть" (отдельно внизу)
        self.close_button = ft.ElevatedButton(
            text="Закрыть",
            on_click=self._on_close_button_click,
            expand=True
        )
        self.footer = ft.Container(
            content=self.close_button,
            alignment=ft.alignment.center,
            padding=10,
        )

        # Основной контейнер панели
        self.content = ft.Column(
            controls=[
                self.header,
                ft.Divider(),
                self.content_area, # Основная область для поля названия
                ft.Divider(),
                self.action_buttons_container, # Кнопки действий
                ft.Divider(), # Разделитель перед кнопкой закрытия
                self.footer, # Кнопка закрыть теперь отдельно внизу
            ],
            expand=True,
        )

    def _on_close_button_click(self, e):
        """Обработчик нажатия на кнопку 'Закрыть' в подвале."""
        # Убедимся, что имя сохранено при закрытии
        self._save_detal_name(None) # <-- Это вызовет _save_detal в конце
        # Вызываем метод close родительского класса, который отвечает за анимацию и логику закрытия
        self.close()

    def open(self, label="деталь"):
        """Открывает панель свойств детали"""
        # Сначала инициализируем содержимое
        self._init_detal_properties()
        # Затем вызываем метод open из родительского класса LeftOpacityPanel
        super().open()

    def _init_detal_properties(self):
        """Инициализирует отображение свойств детали (только название)"""
        # Очищаем предыдущее содержимое
        self.content_area.controls.clear()

        # Проверяем, есть ли деталь
        if not hasattr(self.page, 'detal') or not self.page.detal:
            self.content_area.controls.append(ft.Text("Нет данных о детали"))
            self.content_area.update()
            return

        detal = self.page.detal

        # - РЕДАКТИРУЕМОЕ НАЗВАНИЕ ДЕТАЛИ -
        # Создаем TextField для редактирования названия
        self.name_field = ft.TextField(
            label="Название детали",
            value=getattr(detal, 'name', 'Без имени'),
            expand=True,
            on_submit=self._save_detal_name,
            on_blur=self._save_detal_name,
        )

        # Добавляем поле ввода названия в content_area
        self.content_area.controls.append(self.name_field)
        # -
        self.content_area.update()

    def _save_detal_name(self, e):
        """Сохраняет отредактированное название детали."""
        if not hasattr(self.page, 'detal') or not self.page.detal:
            return

        new_name = self.name_field.value.strip()
        if new_name:
            # Обновляем имя в объекте детали
            self.page.detal.name = new_name
            print(f"Имя детали в памяти обновлено на: {new_name}")
            # --- ИСПРАВЛЕНИЕ: УБРАНО РЕКУРСИВНОЕ ВЫЗОВЫ ---
            # Не вызываем _save_detal здесь, чтобы избежать рекурсии.
            # Сохранение в базу происходит при нажатии кнопки "Сохранить" или при закрытии панели.
            # ---

    def _save_detal(self, e):
        """Сохраняет текущую деталь в базу данных SQLite (uuid в отдельный столбец, проверка/создание столбца по uuid)."""
        if not hasattr(self.page, 'detal') or not self.page.detal:
            show_snackbar(self.page, "Нет данных для сохранения", bgcolor=ft.Colors.RED_700)
            print("Нет данных для сохранения")
            return

        # - НОВЫЙ ЭТАП: ЦЕНТРИРОВАНИЕ ПЕРЕД СОХРАНЕНИЕМ -
        # Убедимся, что последнее введенное имя сохранено *до* центрирования
        # self._save_detal_name(None) # <-- УБРАНО, чтобы избежать рекурсии
        # Центрирование теперь происходит только при нажатии кнопки "Сохранить" или при закрытии,
        # а не при каждом изменении имени в поле ввода.
        # Вызываем центрирование через контейнер
        if (hasattr(self.page, 'container') and
            hasattr(self.page.container, 'canvas') and
            hasattr(self.page.container.canvas, 'center_content')):
            print("Центрирование содержимого перед сохранением...")
            self.page.container.canvas.center_content()
            print("Центрирование завершено перед сохранением.")
        else:
            print("Предупреждение: Не удалось найти метод center_content для вызова перед сохранением.")
        # - КОНЕЦ НОВОГО ЭТАПА -

        detal = self.page.detal
        # Сериализуем данные детали (включая uuid)
        detal_data = self._get_detal_data()
        # Проверка: есть ли данные для сохранения
        if not detal_data:
            show_snackbar(self.page, "Нет данных для сериализации", bgcolor=ft.Colors.RED_700)
            return

        json_data = json.dumps(detal_data, ensure_ascii=False) # ensure_ascii=False для корректного сохранения кириллицы
        detal_name = detal_data.get("name", "Без имени")
        if not detal_name.strip():
            show_snackbar(self.page, "Название детали не может быть пустым", bgcolor=ft.Colors.RED_700)
            return

        # --- ИНТЕГРАЦИЯ: Получаем uuid из объекта детали ---
        detal_uuid = getattr(detal, 'uuid', None)
        if not detal_uuid:
            detal_uuid = create_uuid() # Генерируем новый, если не было
            detal.uuid = detal_uuid # Устанавливаем его в деталь на всякий случай
        # ---

        conn = None
        try:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()

            # --- ИНТЕГРАЦИЯ: Проверяем наличие столбца uuid и создаём его, если нет ---
            print("Проверка наличия столбца 'uuid'...")
            cursor.execute("PRAGMA table_info(detals)")
            columns = [column[1] for column in cursor.fetchall()]
            print(f"Текущие столбцы в таблице 'detals': {columns}")
            if 'uuid' not in columns:
                print("Столбец 'uuid' не найден, создаём его...")
                alter_sql = "ALTER TABLE detals ADD COLUMN uuid TEXT UNIQUE"
                print(f"Выполняем SQL: {alter_sql}")
                cursor.execute(alter_sql)
                conn.commit() # Обязательно зафиксируем изменение структуры
                print("Столбец 'uuid' успешно добавлен.")
                # Повторно проверим структуру
                cursor.execute("PRAGMA table_info(detals)")
                new_columns = [column[1] for column in cursor.fetchall()]
                print(f"Столбцы в таблице 'detals' после ALTER: {new_columns}")
            else:
                print("Столбец 'uuid' уже существует.")
            # ---

            # --- ИЗМЕНЕНИЕ: Проверяем, существует ли деталь с таким uuid ---
            print(f"Проверка существования детали по UUID: {detal_uuid}")
            cursor.execute("SELECT name FROM detals WHERE uuid = ?", (detal_uuid,))
            existing = cursor.fetchone()
            if existing:
                # Если существует (по uuid), обновляем по uuid
                print(f"Найдена существующая запись с UUID {detal_uuid}, обновляем.")
                # cursor.execute("UPDATE detals SET data = ? WHERE name = ?", (json_data, detal_name))
                cursor.execute("UPDATE detals SET data = ?, name = ? WHERE uuid = ?", (json_data, detal_name, detal_uuid))
                conn.commit() # Зафиксируем обновление
                print(f"Деталь '{detal_name}' (UUID: {detal_uuid}) обновлена в базе данных.")
            else:
                # Если не существует (по uuid), вставляем новую запись с uuid
                print(f"Запись с UUID {detal_uuid} не найдена, вставляем новую.")
                # cursor.execute("INSERT INTO detals (name, data) VALUES (?, ?)", (detal_name, json_data))
                cursor.execute("INSERT INTO detals (name, data, uuid) VALUES (?, ?, ?)", (detal_name, json_data, detal_uuid))
                conn.commit() # Зафиксируем вставку
                print(f"Деталь '{detal_name}' (UUID: {detal_uuid}) сохранена в базу данных.")
            # ---
            show_snackbar(self.page, f"Деталь '{detal_name}' сохранена.")
        except sqlite3.Error as error:
            error_msg = f"Ошибка БД при сохранении: {error}"
            print(error_msg)
            show_snackbar(self.page, error_msg, bgcolor=ft.Colors.RED_700)
        except Exception as error:
            error_msg = f"Неожиданная ошибка при сохранении: {error}"
            print(error_msg)
            show_snackbar(self.page, error_msg, bgcolor=ft.Colors.RED_700)
        finally:
            if conn:
                try:
                    conn.close()
                except:
                    pass # Игнорируем ошибки закрытия

    # --- НОВЫЙ МЕТОД: Создание новой детали ---
    def _new_detal(self, e):
        """Создаёт новую пустую деталь и делает её активной."""
        print("Создание новой детали...")
        try:
            # 1. Получаем канвас из контейнера страницы
            grid_canvas = None # GridCanvas
            inner_canvas = None # flet.canvas.Canvas внутри GridCanvas
            if (hasattr(self.page, 'container') and
                hasattr(self.page.container, 'canvas')):
                grid_canvas = self.page.container.canvas # Это GridCanvas
                # Получаем внутренний flet.canvas.Canvas
                if hasattr(grid_canvas, 'canvas'):
                    inner_canvas = grid_canvas.canvas
                else:
                     print("WARNING: Inner flet.canvas.Canvas not found in GridCanvas in _new_detal")
                     show_snackbar(self.page, "Ошибка: Не удалось получить доступ к внутреннему холсту.", bgcolor=ft.Colors.RED_700)
                     return
            else:
                print("WARNING: GridCanvas (page.container.canvas) not found in _new_detal")
                show_snackbar(self.page, "Ошибка: Не удалось получить доступ к холсту.", bgcolor=ft.Colors.RED_700)
                return

            # 2. Создаём новый экземпляр Detal
            #    Передаём page и canvas (GridCanvas)
            #    Detal.draw_detal ожидает GridCanvas для работы с center_cross и т.д.
            new_detal = Detal(page=self.page, canvas=grid_canvas)
            
            # 3. Устанавливаем имя по умолчанию
            new_detal.name = "Деталь без названия"
            # uuid будет сгенерирован автоматически в __init__ Detal или при первом сохранении
            
            # 4. Очищаем канвас
            # Используем правильный путь к shapes: grid_canvas.canvas.shapes
            if inner_canvas and hasattr(inner_canvas, 'shapes'):
                inner_canvas.shapes.clear()
                inner_canvas.update()
                print("Canvas cleared using grid_canvas.canvas.shapes.clear()")
            else:
                # Альтернатива, если доступ к shapes напрямую не удался
                # Вызовем метод очистки из Detal, если он есть и делает то же самое
                # ИЛИ вызовем метод очистки напрямую у grid_canvas, если он реализован
                # Например, если в GridCanvas есть метод clear_content:
                # if hasattr(grid_canvas, 'clear_content'):
                #     grid_canvas.clear_content()
                #     print("Canvas cleared using grid_canvas.clear_content()")
                # А пока просто попробуем через shapes у grid_canvas.canvas
                print("Ошибка: Не удалось получить доступ к shapes внутреннего канваса напрямую.")
                show_snackbar(self.page, "Ошибка: Не удалось очистить холст.", bgcolor=ft.Colors.RED_700)
                return # Прерываем создание, если не удалось очистить
            
            # 5. Рисуем новую (пустую) деталь
            #    Это должно привести к отрисовке креста или начального состояния
            new_detal.draw_detal() # draw_detal внутри использует grid_canvas.canvas.shapes
            
            # 6. Делаем новую деталь активной на странице
            self.page.detal = new_detal
            
            # 7. Обновляем поле имени в этой панели
            if hasattr(self, 'name_field') and self.name_field:
                 self.name_field.value = new_detal.name
                 self.name_field.update()
                 
            # 8. Центрируем (опционально, но логично для новой детали)
            #    center_content вызывается внутри draw_detal или отдельно
            # if hasattr(grid_canvas, 'center_content'):
            #      grid_canvas.center_content()
                 
            print(f"Новая деталь '{new_detal.name}' создана и стала активной.")
            show_snackbar(self.page, f"Новая деталь '{new_detal.name}' создана.")
            
        except Exception as error:
            error_msg = f"Неожиданная ошибка при создании новой детали: {error}"
            print(error_msg)
            import traceback
            traceback.print_exc() # Для отладки
            show_snackbar(self.page, error_msg, bgcolor=ft.Colors.RED_700)
    # ---
    
    # --- НОВЫЙ МЕТОД: Копирование детали ---
    def _copy_detal(self, e):
        """Создаёт копию текущей детали в базе данных с новым UUID и уникальным именем и делает её активной."""
        if not hasattr(self.page, 'detal') or not self.page.detal:
            show_snackbar(self.page, "Нет данных для копирования", bgcolor=ft.Colors.RED_700)
            print("Нет данных для копирования")
            return

        detal = self.page.detal
        # Сериализуем данные детали (включая uuid)
        detal_data = self._get_detal_data()
        # Проверка: есть ли данные для копирования
        if not detal_data:
            show_snackbar(self.page, "Нет данных для сериализации", bgcolor=ft.Colors.RED_700)
            return

        # --- ИСПРАВЛЕНИЕ: Используем глобальный импорт json ---
        json_data = json.dumps(detal_data, ensure_ascii=False) # ensure_ascii=False для корректного сохранения кириллицы
        # ---
        original_name = detal_data.get("name", "Без имени")
        # --- ИЗМЕНЕНИЕ: Формируем новое имя для копии ---
        base_new_name = f"{original_name} - Копия"
        new_name = base_new_name
        counter = 1
        # ---

        # --- ИНТЕГРАЦИЯ: Получаем оригинальный uuid из объекта детали ---
        original_uuid = getattr(detal, 'uuid', None)
        if not original_uuid:
            original_uuid = create_uuid() # Генерируем, если не было (на всякий случай)
            detal.uuid = original_uuid # Устанавливаем его в деталь на всякий случай
        # ---

        # --- ГЕНЕРАЦИЯ НОВОГО UUID ---
        new_uuid = create_uuid()
        # ---

        conn = None
        try:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()

            # --- ПРОВЕРКА СТОЛБЦА UUID (если не был создан ранее) ---
            # (Код проверки/создания столбца uuid аналогичен _save_detal, можно вынести в отдельный метод)
            # Для простоты, предположим, что столбец uuid уже есть.
            # cursor.execute("PRAGMA table_info(detals)")
            # columns = [column[1] for column in cursor.fetchall()]
            # if 'uuid' not in columns:
            #     cursor.execute("ALTER TABLE detals ADD COLUMN uuid TEXT UNIQUE")
            #     conn.commit()
            # ---

            # --- ИЗМЕНЕНИЕ: Проверяем уникальность имени и генерируем новое, если нужно ---
            while True:
                cursor.execute("SELECT name FROM detals WHERE name = ?", (new_name,))
                if not cursor.fetchone():
                    # Имя уникально, выходим из цикла
                    break
                # Имя занято, генерируем новое
                new_name = f"{base_new_name} ({counter})"
                counter += 1
                # Предотвращаем бесконечный цикл (на всякий случай)
                if counter > 1000:
                     raise Exception("Не удалось сгенерировать уникальное имя для копии после 1000 попыток.")
            # ---

            # --- ВСТАВКА НОВОЙ ЗАПИСИ С НОВЫМ UUID И УНИКАЛЬНЫМ ИМЕНЕМ ---
            # Заменяем UUID и имя в JSON-данных для новой записи
            # Используем локальную переменную для словаря, чтобы не перекрывать импорт json
            detal_dict_for_copy = json.loads(json_data)
            detal_dict_for_copy["uuid"] = new_uuid # Обновляем UUID в словаре
            detal_dict_for_copy["name"] = new_name # Обновляем имя в словаре
            updated_json_data_for_copy = json.dumps(detal_dict_for_copy, ensure_ascii=False)

            cursor.execute("INSERT INTO detals (name, data, uuid) VALUES (?, ?, ?)", (new_name, updated_json_data_for_copy, new_uuid))
            conn.commit() # Зафиксируем вставку
            print(f"Копия детали '{original_name}' создана как '{new_name}' с UUID {new_uuid}.")
            
            # --- ИЗМЕНЕНИЕ: Загружаем новую копию и делаем её активной ---
            # 1. Загружаем данные новой копии из БД по новому UUID
            cursor.execute("SELECT data FROM detals WHERE uuid = ?", (new_uuid,))
            row = cursor.fetchone()
            if row:
                copied_detal_json_str = row[0]
                copied_detal_dict = json.loads(copied_detal_json_str)
                
                # 2. Создаём новый объект Detal из данных
                #    Предполагается, что у Detal есть метод from_dict
                copied_detal = Detal.from_dict(self.page, copied_detal_dict)
                if copied_detal:
                    # 3. Устанавливаем канвас для новой детали
                    if (hasattr(self.page, 'container') and
                        hasattr(self.page.container, 'canvas')):
                        copied_detal.canvas = self.page.container.canvas
                    
                    # 4. Заменяем текущую деталь на странице
                    self.page.detal = copied_detal
                    
                    # 5. Перерисовываем новую деталь
                    copied_detal.draw_detal()
                    
                    # 6. Обновляем поле имени в этой панели
                    if hasattr(self, 'name_field') and self.name_field:
                         self.name_field.value = copied_detal.name
                         self.name_field.update()
                         
                    # 7. Центрируем (опционально, но логично)
                    if (hasattr(self.page.container, 'canvas') and
                        hasattr(self.page.container.canvas, 'center_content')):
                         self.page.container.canvas.center_content()
                         
                    print(f"Копия детали '{new_name}' загружена и стала активной.")
                    show_snackbar(self.page, f"Копия детали '{new_name}' создана и загружена.")
                else:
                     print(f"Ошибка: Не удалось создать объект Detal из данных копии UUID {new_uuid}.")
                     show_snackbar(self.page, "Ошибка при создании копии детали.", bgcolor=ft.Colors.RED_700)
            else:
                 print(f"Ошибка: Не удалось найти вставленную копию по UUID {new_uuid} после вставки.")
                 show_snackbar(self.page, "Ошибка при поиске копии детали после создания.", bgcolor=ft.Colors.RED_700)
            # ---
            
        except sqlite3.Error as error:
            error_msg = f"Ошибка БД при копировании: {error}"
            print(error_msg)
            show_snackbar(self.page, error_msg, bgcolor=ft.Colors.RED_700)
        except Exception as error:
            error_msg = f"Неожиданная ошибка при копировании: {error}"
            print(error_msg)
            show_snackbar(self.page, error_msg, bgcolor=ft.Colors.RED_700)
        finally:
            if conn:
                try:
                    conn.close()
                except:
                    pass # Игнорируем ошибки закрытия
    # ---


    def _get_detal_data(self):
        """Сериализует данные детали в словарь."""
        if not hasattr(self.page, 'detal') or not self.page.detal:
            print("Ошибка: Нет объекта detal для сериализации")
            return None

        detal = self.page.detal

        # Сериализуем линии
        lines_info = [line.to_dict() for line in detal.lines]

        # Сериализуем точки
        points_info = [point.to_dict() for point in detal.points]

        # Сериализуем углы
        angles_info = [angle.to_dict() for angle in detal.angles]

        # Сериализуем вальцовки
        valcs_info = [valc.to_dict() for valc in detal.valcs]

        detal_data = {
            "name": getattr(detal, 'name', 'Без имени'),
            "detal_width": getattr(detal, 'detal_width', 0),
            "thickness": getattr(detal, 'thickness', 0),
            "uuid": getattr(detal, 'uuid', ''),
            "lines": lines_info,
            "points": points_info,
            "angles": angles_info,
            "valcs": valcs_info,
            "history": getattr(detal, 'history', []),
            "redo_history": getattr(detal, 'redo_history', [])
        }
        return detal_data

    def _load_detal(self, e):
        """Открывает диалог выбора детали для загрузки из базы данных."""
        print(f"Пытаемся открыть панель. Выбор детали для загрузки.")
        # - ИМПОРТ ВНУТРИ МЕТОДА -
        # Это предотвращает циклический импорт, если LoadDetalDialog импортирует что-то,
        # что в свою очередь импортирует PropertiesDetalPanel
        try:
            from .load_detal_dialog import LoadDetalDialog
            print("LoadDetalDialog успешно импортирован внутри _load_detal")
        except ImportError as ie:
            print(f"Ошибка импорта LoadDetalDialog: {ie}")
            show_snackbar(self.page, "Ошибка загрузки: не удалось открыть диалог.", bgcolor=ft.Colors.RED_700)
            return

        # Создаём диалог
        dialog = LoadDetalDialog()

        def on_detal_loaded_from_dialog(loaded_detal):
            """Callback, вызываемый из LoadDetalDialog после загрузки детали."""
            print(f"Деталь '{loaded_detal.name}' загружена через диалог в PropertiesDetalPanel.")
            # Центрирование уже происходит внутри LoadDetalDialog, если загрузка идёт через него
            # Обновляем поле ввода имени на новое загруженное
            if hasattr(self, 'name_field') and self.name_field:
                self.name_field.value = loaded_detal.name
                self.name_field.update()

        # *** ЗАКРЫВАЕМ ТЕКУЩУЮ ПАНЕЛЬ СВОЙСТВ ДЕТАЛИ (скрываем с помощью offset) ***
        # Вызываем метод close родительского класса, чтобы сдвинуть offset
        super().close() # Вызываем close из LeftOpacityPanel
        print("PropertiesDetalPanel анимация закрытия запущена.")
        # ***

        # Открываем диалог
        # Сохраняем page в локальную переменную, чтобы избежать проблем с изменением self.page
        current_page = self.page
        dialog.open(current_page, selected_callback=on_detal_loaded_from_dialog)
        print("Диалог загрузки детали открыт.")

    def close(self, e=None):
        """Закрывает панель свойств детали."""
        # Убедимся, что имя сохранено при закрытии
        # self._save_detal_name(None) # <-- УБРАНО, вызов из _on_close_button_click
        # Анимация закрытия (установка offset за пределы экрана)
        self.offset = ft.Offset(-1, 0)
        self.is_open = False
        self.update()
        # Вызов внешнего обработчика закрытия, если он задан
        if hasattr(self, 'on_close') and self.on_close:
            self.on_close()
