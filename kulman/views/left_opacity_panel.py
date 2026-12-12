import flet as ft

class LeftOpacityPanel(ft.Container):
    def __init__(self, on_close, width=300, height=600, bgcolor_opacity=0.8, bgcolor=ft.Colors.BLUE_GREY_900):
        super().__init__(
            width=width,
            height=height,
            bgcolor=ft.Colors.with_opacity(bgcolor_opacity, bgcolor),
            border_radius=ft.border_radius.only(top_right=10, bottom_right=10),
            padding=20,
            offset=ft.Offset(-1, 0),  # Изначально панель скрыта за пределами экрана
            animate_offset=ft.Animation(300, "easeOut"),
        )
        self.on_close = on_close
        self.opacity_slider = ft.Slider(
            min=0, max=1, divisions=10, value=bgcolor_opacity, label="{value}", on_change=self.update_opacity
        )
        self.is_open = False  # Состояние панели (открыта/закрыта)

    def update_opacity(self, e):
        """Обновляет прозрачность панели"""
        self.bgcolor = ft.Colors.with_opacity(self.opacity_slider.value, ft.Colors.BLUE_GREY_900)
        self.update()

    def toggle(self):
        """Переключает видимость панели"""
        if self.is_open:
            self.close()
        else:
            self.open()

    def open(self):
        """Открывает панель"""
        self.offset = ft.Offset(0, 0)  # Сдвигаем панель на экран
        self.is_open = True
        self.update()

    def close(self, e=None): 
        """Закрытие панели."""
        self.offset = ft.Offset(-1, 0) # Сдвигаем панель за пределы экрана
        self.is_open = False
        self.update()
        if self.on_close: 
            self.on_close(e) 
            
    def update_size(self, page_width, page_height):
        """Обновляет размеры панели"""
        if page_width < 600:  # Считаем, что это смартфон
            self.width = page_width  # 100% ширины экрана
        else:
            self.width = page_width * 0.3  # 30% ширины экрана
        
        self.height = min(600, page_height * 0.9)  # Максимальная высота 90% экрана
        self.top = 60  # Отступ сверху 60 пикселей
        
        # Проверяем, добавлена ли панель на страницу
        if self.page:
            self.update()