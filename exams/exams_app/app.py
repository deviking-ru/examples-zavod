import os
import flet as ft
from core import logger
from frontend.views.main import Screen
from core import ExamSession

def main(page: ft.Page):
    page.title = "Grand Line  -  Экзаменатор"
    page.theme_mode = ft.ThemeMode.DARK
    page.exam_session = ExamSession()
    
    screen = Screen(page)
    logger.info('Grand Line exams started')
    screen.build()



if __name__ == '__main__':
    
    ft.app(
        target=main,
        view=ft.WEB_BROWSER,
        port=7770,
        host="0.0.0.0",
        assets_dir="assets",
        web_renderer="canvaskit",
        # route_url_strategy="path"  
    )

