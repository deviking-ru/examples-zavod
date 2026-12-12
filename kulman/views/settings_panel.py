# views/settings_panel.py
import flet as ft
from .left_opacity_panel import LeftOpacityPanel

class SettingsPanel(LeftOpacityPanel):
    def __init__(self, on_close, switch_theme_button): # Принимаем кнопку темы
        super().__init__(on_close=on_close)
        self.switch_theme_button = switch_theme_button # Сохраняем ссылку

        # Заголовок
        self.header = ft.Container(
            content=ft.Text("Настройки", size=24, weight=ft.FontWeight.BOLD),
            alignment=ft.alignment.center,
            padding=10,
        )

        # Добавляем opacity_slider в SettingsPanel, так как он используется
        self.opacity_slider = ft.Slider(min=0, max=1, divisions=10, label="{value}%")

        # Тело (список параметров с прокруткой)
        self.body = ft.ListView(
            controls=[
                ft.Divider(),
                ft.Text("Изменение темы приложения:"), # <-- ИЗМЕНЕНО: Текст пункта
                ft.Container(content=self.switch_theme_button, padding=5), # Кнопка переключения темы - первый элемент в списке
                ft.Divider(),
                ft.Text("Прозрачность:"),
                self.opacity_slider, # <-- Используем локальный opacity_slider
                ft.Text("Доп.настройки 1:"),
                ft.Slider(min=0, max=100, divisions=10, label="{value}%"),
                ft.Text("Доп.настройки 2:"),
                ft.Dropdown(
                    options=[
                        ft.dropdown.Option("Опция 1"),
                        ft.dropdown.Option("Опция 2"),
                        ft.dropdown.Option("Опция 3"),
                    ],
                    value="Опция 1",
                ),
                ft.Text("Checkbox Settings:"),
                ft.Checkbox(label="Параметр A", value=False),
                ft.Checkbox(label="Параметр B", value=True),
                ft.Checkbox(label="Параметр C", value=False),
                ft.Checkbox(label="Параметр D", value=True),
            ],
            expand=True,
            spacing=10,
            padding=10,
        )

        # Подвал (кнопка "Закрыть")
        # Меняем on_click с save_settings на _on_close_button_click
        # Но теперь _on_close_button_click будет вызывать save_settings
        self.footer = ft.Container(
            content=ft.ElevatedButton("Закрыть", on_click=self._on_close_button_click), # <-- ИЗМЕНЕНО
            alignment=ft.alignment.center,
            padding=10,
        )

        # Основной контейнер панели
        self.content = ft.Column(
            controls=[
                self.header,
                self.body,
                self.footer,
            ],
            spacing=0,
            expand=True,
        )

    # Метод для сохранения настроек
    def save_settings(self, e): # Принимаем e, как и другие обработчики
        """Сохранение настроек (если нужно реализовать логику сохранения)"""
        print("Настройки сохранены!")
        # Тут можно добавить логику сохранения значений из полей ввода, слайдеров и т.д.
        # Например:
        # saved_opacity = self.opacity_slider.value
        # settings.opacity = saved_opacity
        # settings.save_to_file() # или в базу данных

        # Закрываем панель, но НЕ вызываем self.on_close
        # Просто вызываем родительский close, который сдвинет offset и обновит is_open
        # super().close() не подходит, потому что он вызывает self.on_close
        # Нужно повторить логику close, но без вызова self.on_close
        self.offset = ft.Offset(-1, 0) # Сдвигаем панель за пределы экрана
        self.is_open = False
        self.update()
        # Не вызываем self.on_close()!

    # Новый метод для обработки нажатия на кнопку "Закрыть"
    def _on_close_button_click(self, e): # <-- НОВЫЙ МЕТОД
        """Обработчик нажатия на кнопку 'Закрыть' внутри панели."""
        print("Кнопка 'Закрыть' на панели настроек нажата.")
        # Вызываем метод сохранения настроек
        self.save_settings(e) # <-- Вызываем save_settings, передавая e