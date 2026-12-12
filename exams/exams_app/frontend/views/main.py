# views/main.py
import flet as ft
from .header import Header
from .examarea import ExamList

class Screen:
    def __init__(self, page: ft.Page):
        self.page = page
        self.header = Header()
        self.examarea = ExamList(page)
        
    def build(self, **kwargs):
        self.page.screen_objects = self
        self.page.views.append(
            ft.View(
                route='/', 
                controls=[
                    ft.Column(
                        expand=True,
                        controls=[
                            self.header,
                            ft.Divider(height=1, color=ft.Colors.GREY_700),
                            self.examarea,
                        ],
                        alignment=ft.MainAxisAlignment.START,
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=20
                    )
                ],
                padding=20,
                spacing=20
            )
        )
        self.page.update()