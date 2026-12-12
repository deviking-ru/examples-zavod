import flet as ft


class Header(ft.Row):
    def __init__(self):
        super().__init__()
        # Выравниваем заголовок по центру
        self.alignment = ft.MainAxisAlignment.CENTER
        self.headertext = ft.Text(
            "Grand Line - Экзаменатор", 
            style=ft.TextThemeStyle.TITLE_LARGE,
            text_align=ft.TextAlign.CENTER,  # Выравнивание текста по центру
        )
        self.controls = [
            self.headertext,
        ]

    def build(self):
        self.page.header_objects = self
