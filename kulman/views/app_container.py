# views/app_container.py
import flet as ft
from .properties_panel import PropertiesPanel
from .properties_detal import PropertiesDetalPanel
from .grid_canvas import GridCanvas
from .draw_area import DrawArea
from .settings_panel import SettingsPanel
from .search_panel import SearchPanel
from .tools_edit_panel import ToolsEditPanel
# --- ИМПОРТИРУЕМ НОВУЮ ПАНЕЛЬ ---
from .information_panel import InformationPanel
# --- --- --- --- --- --- --- --- --- --- ---


class AppContainer:
    def __init__(self, page: ft.Page):
        self.page = page
        self.page.container = self

        # Инициализация компонентов
        self.properties_panel = PropertiesPanel(page=self.page, on_close=self.close_properties_panel)
        self.properties_detal_panel = PropertiesDetalPanel(page=self.page, on_close=self.close_properties_detal_panel)        
        self.canvas = GridCanvas(self.page, {"block_width": 65, "block_height": 65})
        self.draw_area = DrawArea(self.page, self.canvas, self)
        # self.settings_panel = SettingsPanel(on_close=self.close_settings_panel) # УБРАЛИ
        self.search_panel = SearchPanel(on_close=self.close_search_panel)
        self.tools_edit_panel = ToolsEditPanel(page=self.page, on_close=self.close_tools_edit_panel)

        # --- ДОБАВЛЯЕМ АТРИБУТ ДЛЯ НОВОЙ ПАНЕЛИ ---
        self.information_panel = None
        # --- --- --- --- --- --- --- --- --- --- --- --- ---


        self.page.overlay.append(self.properties_panel)
        self.page.overlay.append(self.properties_detal_panel)

    # --- НОВЫЙ МЕТОД: ИНИЦИАЛИЗАЦИЯ ИНФОРМАЦИОННОЙ ПАНЕЛИ ---
    def initialize_information_panel(self, information_button, on_close_callback):
        """Инициализирует информационную панель."""
        # Передаём кнопку и колбэк для закрытия (теперь это close_information_panel из AppInitializer)
        self.information_panel = InformationPanel(
            page=self.page,
            on_close=on_close_callback # <-- Теперь это close_information_panel
        )
    # --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- ---


    def initialize_settings_panel(self, switch_theme_button, on_close_callback):
        """Инициализирует панель настроек с кнопкой переключения темы."""
        self.settings_panel = SettingsPanel(switch_theme_button=switch_theme_button, on_close=on_close_callback)
        # --- ДОБАВЛЯЕМ settings_panel В page.overlay ---
        self.page.overlay.append(self.settings_panel)
        # --- --- --- --- --- --- --- --- --- --- --- --- ---


    def close_properties_panel(self, e=None):
        """Закрывает панель свойств."""
        if self.properties_panel.is_open:
            self.properties_panel.close()

    def close_properties_detal_panel(self, e=None):
        """Закрывает панель свойств детали."""
        if self.properties_detal_panel.is_open:
            self.properties_detal_panel.close()

    def close_settings_panel(self, e=None):
        """Закрывает панель настроек."""
        if self.settings_panel.is_open:
            self.settings_panel.close()

    def close_search_panel(self, e=None):
        """Закрывает панель поиска."""
        if self.search_panel.is_open:
            self.search_panel.close()

    def close_tools_edit_panel(self, e=None):
        """Закрывает панель инструментов редактирования."""
        if self.tools_edit_panel.is_open:
            self.tools_edit_panel.close()

    # --- НОВЫЙ МЕТОД: ЗАКРЫТИЕ ИНФОРМАЦИОННОЙ ПАНЕЛИ ---
    # Не нужен для передачи в панель, но может быть полезен для прямого вызова
    def close_information_panel(self, e=None):
        """Закрывает информационную панель."""
        if self.information_panel and self.information_panel.is_open:
            self.information_panel.close()
    # --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- ---