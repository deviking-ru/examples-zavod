# views/information_panel.py
import flet as ft
from .left_opacity_panel import LeftOpacityPanel

class InformationPanel(LeftOpacityPanel):
    def __init__(self, page, on_close, width=300, height=600, bgcolor_opacity=0.8, bgcolor=ft.Colors.BLUE_GREY_900):
        super().__init__(
            on_close=on_close,
            width=width,
            height=height,
            bgcolor_opacity=bgcolor_opacity,
            bgcolor=bgcolor
        )
        self.page = page  # Сохраняем page как атрибут

        # Заголовок
        # Инициализируем текст заголовка с плейсхолдером
        self.header_text = ft.Text("Заголовок", size=24, weight=ft.FontWeight.BOLD)
        self.header = ft.Container(
            content=self.header_text,
            alignment=ft.alignment.center,
            padding=10,
        )

        # Создаем вкладки
        tab_content_info = ft.Container(
            content=ft.Text("Ограничено в демо версии", size=16),
            alignment=ft.alignment.center,
            expand=True
        )
        tab_content_howto = ft.Container(
            content=ft.Text("Ограничено в демо версии", size=16),
            alignment=ft.alignment.center,
            expand=True
        )
        tab_content_cnc = ft.Container(
            content=ft.Text("Ограничено в демо версии", size=16),
            alignment=ft.alignment.center,
            expand=True
        )

        self.body = ft.Tabs(
            selected_index=0,
            tabs=[
                ft.Tab(text="Описание", content=tab_content_info),
                ft.Tab(text="Шаги изготовления", content=tab_content_howto),
                ft.Tab(text="Прогр. для ЧПУ", content=tab_content_cnc),
            ],
            expand=True,
        )

        # Подвал (кнопка "Закрыть")
        self.footer = ft.Container(
            content=ft.ElevatedButton("Закрыть", on_click=self._on_close_button_click),
            alignment=ft.alignment.center,
            padding=10,
        )

        # Основной контейнер панели
        self.content = ft.Column(
            controls=[
                self.header,
                ft.Divider(),  # Разделитель между заголовком и телом
                self.body,
                ft.Divider(),  # Разделитель между телом и подвалом
                self.footer,
            ],
            expand=True,  # Колонка занимает всё доступное пространство
        )

        # Добавляем контейнер с контентом в саму панель (Container)
        self.content_ctrl = ft.Container(
            content=self.content,
            padding=10,
        )
        # Заменяем стандартное содержимое LeftOpacityPanel
        self.content = self.content_ctrl

    def open(self):
        """Переопределяем метод open, чтобы обновить заголовок перед открытием."""
        # Обновляем текст заголовка актуальным названием детали при открытии панели
        detal_name = getattr(self.page, 'detal', None)
        if detal_name and hasattr(detal_name, 'name'):
            display_name = detal_name.name
        else:
            display_name = "Название чертежа"
        self.header_text.value = display_name
        # Вызываем метод open родительского класса для отображения панели
        super().open()

    def _on_close_button_click(self, e):
        """Обработчик нажатия на кнопку 'Закрыть' внутри панели."""
        print("Кнопка 'Закрыть' на информационной панели нажата.")
        # Вызываем метод закрытия из родительского класса
        self.close()
