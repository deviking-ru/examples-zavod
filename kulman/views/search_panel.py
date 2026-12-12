# views/search_panel.py
import flet as ft
import json
from .left_opacity_panel import LeftOpacityPanel
from core.config import settings
from core.detal import Detal
import sqlite3
from utils.views import show_snackbar, center_content # Импортируем необходимые функции

def execute_query(query, params=None):
    """Выполняет SQL-запрос к базе данных."""
    conn = sqlite3.connect(settings.DB_PATH)
    cursor = conn.cursor()
    if params:
        cursor.execute(query, params)
    else:
        cursor.execute(query)
    results = cursor.fetchall()
    conn.close()
    return results

class SearchPanel(LeftOpacityPanel):
    """Панель поиска чертежей"""
    def __init__(self, on_close, width=300, height=600, bgcolor_opacity=0.8, bgcolor=ft.Colors.BLUE_GREY_900):
        super().__init__(on_close, width=width, height=height, bgcolor_opacity=bgcolor_opacity, bgcolor=bgcolor)

        # Установка отступов сверху и снизу
        self.top = 50
        self.bottom = 50

        # Атрибуты для хранения состояния
        self.page = None
        self.selected_callback = None

        # Заголовок
        self.header = ft.Container(
            content=ft.Text("Поиск чертежей", size=24, weight=ft.FontWeight.BOLD),
            alignment=ft.alignment.center,
            padding=10,
        )

        # Поле поиска
        self.search_field = ft.TextField(
            hint_text="Введите название чертежа для поиска",
            on_change=self.filter_drawings,
            width=300
        )

        # Список результатов
        self.results_listview = ft.ListView(
            expand=True,
            spacing=10,
            padding=10,
        )

        # Основной контейнер верхней части панели
        self.main_content = ft.Column(
            controls=[
                self.header,
                self.search_field,
                self.results_listview,
            ],
            spacing=0,
            expand=True,
        )

        # Подвал с кнопкой "Закрыть"
        self.footer = ft.Container(
            content=ft.Row(
                controls=[
                    ft.ElevatedButton(
                        text="Закрыть",
                        on_click=self.close,
                        expand=True
                    )
                ],
                alignment=ft.MainAxisAlignment.CENTER,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=10,
        )

        # Основной контейнер панели
        self.content = ft.Container(
            content=ft.Column(
                controls=[
                    self.main_content,
                    ft.Divider(),
                    self.footer
                ],
                spacing=0,
                expand=True,
            ),
            padding=10,
        )

    def open(self, page=None, selected_callback=None):
        """Открывает панель поиска."""
        print("Открытие панели поиска...")
        if page:
            self.page = page
        else:
            print("WARNING: page is None in SearchPanel.open. self.page may not be set before refresh_results.")

        if selected_callback:
            self.selected_callback = selected_callback

        # - ПРОВЕРКА -
        if not self.page:
            print("ERROR: self.page is still None before calling refresh_results. Cannot refresh.")
            return
        # -

        # *** НОВОЕ: Вызываем simulate_input ПОСЛЕ super().open() ***
        # Вызываем метод open родительского класса ДО обновления содержимого
        super().open() # <-- Добавляем панель на page.overlay

        # Обновляем результаты
        self.refresh_results() # <-- ТУТ ПРОИСХОДИТ ОБНОВЛЕНИЕ ListView и, возможно, search_field

        # - ИЗМЕНЕНИЕ: Убираем фокус с поля ввода -
        # Проверим, что search_field существует и обновим его состояние фокуса
        if hasattr(self, 'search_field') and self.search_field:
            self.search_field.focused = False
            # self.search_field.update() # <- Не обновляем тут, page.update() ниже обновит всё
        # -
        
        # Симуляция ввода теперь вызывается ПОСЛЕ добавления панели и обновления её содержимого
        self.simulate_input() # <-- Вот сюда переместили

        # Обновляем страницу, чтобы изменения (включая снятие фокуса и симуляцию ввода) вступили в силу
        self.page.update() # <-- Обновляем страницу после всех изменений

        print("- Завершение обработки открытия панели")

    def refresh_results(self):
        """Обновление результатов поиска"""
        print("- Обновление результатов поиска началось")
        if not self.page:
            print("ERROR: self.page is None in refresh_results. Cannot fetch drawings.")
            return
        # ---
        drawings = self.fetch_saved_drawings() # <-- drawings - это список словарей
        # ---

        # *** ИЗМЕНЕНИЕ: Проверяем, есть ли детали ***
        if not drawings:
            # Если список пуст, показываем сообщение
            self.results_listview.controls = [ft.Text("Ничего не найдено", italic=True, color=ft.Colors.GREY_400)]
        else:
            # Если есть детали, создаём плитки
            list_tiles = self.create_list_tiles(drawings) # <-- Преобразуем словари в ListTile
            self.results_listview.controls = list_tiles # <-- Присваиваем ListTile
        # ***

        self.results_listview.update() # <-- Обновляем только ListView
        print("- Обновление результатов поиска завершилось")

    def fetch_saved_drawings(self):
        """Получает список сохраненных чертежей из базы данных."""
        print("- Запрос списка деталей из БД начался")
        drawings = []
        try:
            # Используем execute_query из этого файла
            rows = execute_query("SELECT id, name FROM detals ORDER BY name")
            for row in rows:
                drawings.append({"id": row[0], "name": row[1]}) # <-- Возвращаем словари
            print(f"- Получено {len(drawings)} деталей из БД")
        except Exception as e:
            print(f"Ошибка при получении списка чертежей: {e}")
            # show_snackbar(self.page, f"Ошибка при загрузке списка: {e}, bgcolor=ft.Colors.RED_700)
        return drawings

    # --- МЕТОД create_list_tiles ---
    def create_list_tiles(self, drawings):
        """Создает список элементов ListTile для отображения чертежей."""
        list_tiles = []
        for drawing in drawings:
            list_tile = ft.ListTile(
                title=ft.Text(drawing['name']),
                on_click=self.handle_drawing_selection,
                data=drawing,  # Сохраняем ID и имя
                leading=ft.Icon(ft.Icons.DESCRIPTION),
            )
            list_tiles.append(list_tile)
        return list_tiles
    # ---


    def close(self, *args):
        """Закрытие панели поиска."""
        # Просто вызываем метод закрытия панели
        super().close() # Используем родительский метод закрытия
        if self.on_close: # Вызываем callback при закрытии, если он задан
            self.on_close()

    def filter_drawings(self, e):
        """Фильтрует список чертежей на основе ввода в поле поиска."""
        query = e.control.value.lower()
        drawings = self.fetch_saved_drawings()
        if query:
            drawings = [d for d in drawings if query in d['name'].lower()]

        # *** ИЗМЕНЕНИЕ: Проверяем, есть ли детали после фильтрации ***
        if not drawings:
            # Если список пуст, показываем сообщение
            self.results_listview.controls = [ft.Text("Ничего не найдено...", italic=True, color=ft.Colors.GREY_400)]
        else:
            # Если есть детали, создаём плитки
            self.results_listview.controls = self.create_list_tiles(drawings)
        # ***

        self.results_listview.update() # <-- Обновляем только ListView


    def handle_drawing_selection(self, event):
        """Обработчик выбора чертежа из списка"""
        print("- Выбран чертеж из списка")
        # Получаем данные детали из атрибута data
        selected_data = event.control.data if hasattr(event.control, 'data') else None
        if not selected_data:
            error_msg = "Ошибка: Не удалось определить выбранную деталь"
            print(error_msg)
            if self.page:
                show_snackbar(self.page, error_msg, bgcolor=ft.Colors.RED_700)
            return

        detal_id = selected_data.get("id")
        detal_name = selected_data.get("name", "Без имени")

        print(f"- Выбрана деталь: {detal_name} (ID: {detal_id})")

        try:
            # Загружаем данные детали из базы
            details = execute_query("SELECT data FROM detals WHERE id=?", (detal_id,))
            if details:
                drawing_data_json = details[0][0]
                drawing_data = json.loads(drawing_data_json)

                # Создаем новую деталь из данных
                page_to_use = self.page
                if not page_to_use:
                    error_msg = "Ошибка: self.page равен None в handle_drawing_selection"
                    print(error_msg)
                    show_snackbar(self.page, error_msg, bgcolor=ft.Colors.RED_700)
                    return

                # Получаем канвас
                container = getattr(page_to_use, 'container', None)
                canvas = getattr(container, 'canvas', None) if container else None
                if not canvas:
                    print("WARNING: Canvas not found in page.container in SearchPanel.handle_drawing_selection")

                # Создаем новую деталь из данных, передавая page
                new_detal = Detal.from_dict(page_to_use, drawing_data)
                new_detal.canvas = canvas # Явно устанавливаем канвас, если он был найден

                # Дополнительно применяем автоматическое масштабирование и центрирование
                if self.page.narrow_screen:
                    new_detal.auto_scale_and_center()

                # Заменяем текущую деталь на новую
                self.page.detal = new_detal
                new_detal.draw_detal()

                # --- ИСПРАВЛЕНИЕ: Вызов draw_arrow_indicator после загрузки детали ---
                # Убедимся, что canvas существует и может отрисовать стрелку
                if container and hasattr(container, 'canvas'):
                    container.canvas.draw_arrow_indicator()
                # ---

                # --- НОВОЕ ИСПРАВЛЕНИЕ: Центрирование содержимого после загрузки ---
                # Проверяем, можно ли вызвать центрирование у canvas
                if container and hasattr(container, 'canvas') and hasattr(container.canvas, 'center_content'):
                    print("Центрирование содержимого после загрузки детали из SearchPanel...")
                    container.canvas.center_content()
                    print("Центрирование выполнено.")
                else:
                    print("Предупреждение: canvas или метод center_content недоступен для центрирования.")
                # ---


                # Вызываем callback, если он задан
                if self.selected_callback:
                    self.selected_callback(new_detal)

                print(f"Чертеж '{detal_name}' успешно загружен и восстановлен.")
            else:
                error_msg = "Ошибка: Данные для выбранной детали не найдены"
                print(error_msg)
                if self.page:
                    show_snackbar(self.page, error_msg, bgcolor=ft.Colors.RED_700)

        except json.JSONDecodeError as je:
            error_msg = f"Ошибка декодирования JSON: {je}"
            print(error_msg)
            if self.page:
                show_snackbar(self.page, error_msg, bgcolor=ft.Colors.RED_700)
        except Exception as e:
            error_msg = f"Ошибка при загрузке детали: {e}"
            print(error_msg)
            if self.page:
                show_snackbar(self.page, error_msg, bgcolor=ft.Colors.RED_700)

    def simulate_input(self):
        """Симуляция ввода для обновления результатов"""
        print("- Начало симуляции ввода")
        if self.search_field:
            # self.search_field.focus() # УБРАНО: не ставим фокус
            self.search_field.value = " "
            self.search_field.update()
            self.search_field.value = ""
            self.search_field.update()
        print("- Завершение симуляции ввода")

    def on_panel_opened(self):
        """Обработчик события открытия панели"""
        print("- SearchPanel открылся") # Логирование
        # self.refresh_results() # Вызов из open() уже делает это