# views/kulman.py
import flet as ft
import logging
import json
import sqlite3
from views.app_initializer import AppInitializer
from core.detal import Detal
from .app_container import AppContainer
from utils.monitoring import start_monitoring, stop_monitoring
from utils.icons_width import get_icon
from utils.views import show_snackbar
from core.config import settings

# Настройка логирования
logging.basicConfig(level=logging.DEBUG)
log = logging.getLogger(__name__)

class Kulman:
    def __init__(self, page: ft.Page, initial_detal: Detal = None, initial_uuid_to_load: str = None): # Добавляем параметр
        self.page = page
        self.session_id = page.session_id  # Сохраняем идентификатор сессии
        self.container = AppContainer(page)
        self.initializer = AppInitializer(page, self.container)
        self.initializer.initialize_components()

        # Загружаем или создаём новую деталь
        if initial_detal:
             # Присваиваем загруженную деталь
             self.page.detal = initial_detal
             # Устанавливаем ссылку на page у детали, если не установлена
             if initial_detal.page is not page:
                initial_detal.page = page
             # Устанавливаем ссылку на canvas у детали, если не установлена
             if initial_detal.canvas is not self.container.canvas:
                initial_detal.canvas = self.container.canvas
             # Рисуем загруженную деталь
             initial_detal.draw_detal()
             # Центрируем её
             if hasattr(self.container.canvas, 'center_content'):
                self.container.canvas.center_content()
        else:
             # Создаём пустую деталь, как раньше
             self.page.detal = Detal(page, self.container.canvas)

        # Создаем пустой контейнер для иконок
        self.icon_container = ft.Container()

        # Регистрируем мониторинг размеров окна, передавая ссылку на Kulman
        start_monitoring(self, page, self.container.canvas, self.session_id)

        # Обработчики событий подключения и отключения
        page.on_disconnect = self.on_session_disconnected

        # --- ИЗМЕНЕНИЕ: Проверяем, нужно ли загрузить деталь по UUID после инициализации ---
        if initial_uuid_to_load:
            print(f"Попытка отложенной загрузки детали по UUID: {initial_uuid_to_load}")
            # Используем тот же метод, что и в Detal.load_detal_by_uuid
            # Попробуем импортировать execute_query из search_panel
            try:
                from views.search_panel import execute_query
            except ImportError as ie:
                print(f"Ошибка импорта execute_query для отложенной загрузки: {ie}")
                show_snackbar(self.page, "Ошибка: Не удалось получить доступ к базе данных.", bgcolor=ft.Colors.RED_700)
                self._pending_detal_to_draw = None
                return

            try:
                # Используем execute_query для поиска детали по UUID
                query_result = execute_query("SELECT data FROM detals WHERE uuid = ?", (initial_uuid_to_load,))
                if query_result:
                    json_str = query_result[0][0] # Получаем JSON строку
                    detal_dict = json.loads(json_str)
                    # Загружаем деталь из словаря, передав self.page
                    loaded_detal = Detal.from_dict(page=self.page, data=detal_dict)
                    if loaded_detal:
                        print(f"Деталь успешно загружена из UUID (отложенная загрузка): {initial_uuid_to_load}")
                        # Заменяем текущую деталь на загруженную
                        self.page.detal = loaded_detal
                        # Устанавливаем canvas, если не установлен
                        if loaded_detal.canvas is not self.container.canvas:
                            loaded_detal.canvas = self.container.canvas
                        # Сохраняем для отложенной отрисовки в app.py
                        self._pending_detal_to_draw = loaded_detal
                        print("Загруженная деталь установлена. Ожидание отрисовки из app.py.")
                    else:
                        print(f"Не удалось создать объект детали из данных для UUID (отложенная загрузка): {initial_uuid_to_load}")
                        show_snackbar(self.page, "Ошибка при создании объекта детали.", bgcolor=ft.Colors.RED_700)
                        self._pending_detal_to_draw = None
                else:
                    print(f"Деталь с UUID (отложенная загрузка) не найдена: {initial_uuid_to_load}")
                    show_snackbar(self.page, "Деталь не найдена.", bgcolor=ft.Colors.RED_700)
                    self._pending_detal_to_draw = None
            except json.JSONDecodeError as error:
                error_msg = f"Ошибка при разборе JSON для UUID (отложенной загрузки) {initial_uuid_to_load}: {error}"
                print(error_msg)
                show_snackbar(self.page, error_msg, bgcolor=ft.Colors.RED_700)
                self._pending_detal_to_draw = None
            except Exception as error: # Обработка других ошибок, включая возможные ошибки execute_query
                error_msg = f"Неожиданная ошибка при загрузке детали по UUID (отложенной загрузки): {error}"
                print(error_msg)
                show_snackbar(self.page, error_msg, bgcolor=ft.Colors.RED_700)
                self._pending_detal_to_draw = None
        else:
            self._pending_detal_to_draw = None
        # ---


    def finalize_detal_load(self):
        """Вызывается из app.py после page.update() для отрисовки предварительно загруженной детали."""
        if hasattr(self, '_pending_detal_to_draw') and self._pending_detal_to_draw:
            loaded_detal = self._pending_detal_to_draw
            try:
                # Применяем масштабирование и центрирование
                if self.page.narrow_screen:
                    loaded_detal.auto_scale_and_center()

                # Рисуем деталь
                loaded_detal.draw_detal()

                # --- ИСПРАВЛЕНИЕ: Вызов центрирования после отрисовки ---
                # Проверяем, можно ли вызвать центрирование у canvas
                if hasattr(self.container, 'canvas') and hasattr(self.container.canvas, 'center_content'):
                    print("Центрирование содержимого после загрузки детали по UUID (finalize_detal_load)...")
                    self.container.canvas.center_content()
                    print("Центрирование выполнено (finalize_detal_load).")
                else:
                    print("Предупреждение: canvas или метод center_content недоступен для центрирования (finalize_detal_load).")
                # ---


                # Обновляем стрелку
                self.container.canvas.draw_arrow_indicator()

                # Сообщаем, что деталь отрисована
                print("Деталь отрисована (в finalize_detal_load).")
            except Exception as render_error:
                print(f"Ошибка при отрисовке/центрировании в finalize_detal_load: {render_error}")
                show_snackbar(self.page, f"Ошибка отрисовки детали: {render_error}", bgcolor=ft.Colors.RED_700)
            # Сбрасываем флаг
            self._pending_detal_to_draw = None
        
    def set_icon(self):
        """
        Устанавливает нужную иконку в зависимости от ширины экрана.
        """
        self.icon_container.content = get_icon(self.page.narrow_screen)
        self.page.update()

    def build(self):
        """Строим интерфейс."""
        main_interface = ft.Stack(
            controls=[
                # Основной интерфейс
                ft.Column(
                    controls=[
                        ft.Row(
                            controls=[
                                self.initializer.editing_button,  # Кнопка редактирования
                                self.initializer.search_button,  # Кнопка поиска
                                self.initializer.share_button,  # Кнопка поделиться
                                self.initializer.settings_button, # <-- ДОБАВЛЯЕМ КНОПКУ НАСТРОЕК
                                # --- МЕНЯЕМ КНОПКУ ---
                                # self.initializer.switch_theme,  # Кнопка темы
                                self.initializer.information_button, # Кнопка информации
                                # --- --- --- --- --- --- ---
                            ],
                            height=50,  # Высота панели
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,   # Выравнивание контролов по горизонтали
                        ),
                        # Контейнер с иконкой размещаем ниже панели
                        ft.Row(
                            controls=[
                                self.icon_container,  # Добавляем контейнер с иконкой
                            ],
                            alignment=ft.MainAxisAlignment.CENTER,  # Выравниваем по центру
                            vertical_alignment=ft.CrossAxisAlignment.START,  # Выравниваем вертикально сверху
                        ),
                        self.container.canvas,  # Используем канвас из контейнера (без вызова build())
                    ],
                    expand=True,
                ),
                # Панели (добавляем в Stack поверх основного контента)
                # self.container.settings_panel, # <-- ПЕРЕНОСИМ В app_container.py В overlay
                self.container.search_panel,
                self.container.tools_edit_panel,  # Добавляем панель инструментов редактирования
                # self.container.properties_panel,  # добавлен в page.overlay
                # --- БОЛЬШЕ НЕ ДОБАВЛЯЕМ ИНФОРМАЦИОННУЮ ПАНЕЛЬ СЮДА ---
                # self.container.information_panel, # <-- УБРАНО ОТСЮДА
                # --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- ---
            ],
            expand=True
        )

        # Инициализация размеров при старте
        self.initializer.on_resize(width=self.page.width, height=self.page.height)
        
        return main_interface

    # Обработчик открытия панели поиска
    def open_search_panel(self, e):
        # Открываем панель поиска
        self.container.search_panel.open()
        # Обновляем результаты и симулируем ввод
        self.container.search_panel.refresh_results()
        self.container.search_panel.simulate_input()

    def on_session_disconnected(self, e):
        """
        Обработчик события отключения клиента.
        Останавливает мониторинг размеров окна.
        """
        stop_monitoring(self.session_id)
        log.info(f"Session disconnected: {self.session_id}")  # Использование нашего логгера
