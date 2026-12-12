# utils/icons.py
import flet as ft

def get_icon(is_narrow):
    """
    Возвращает подходящую иконку в зависимости от ширины экрана.
    """
    if is_narrow:
        return ft.Icon(name=ft.Icons.SMARTPHONE_ROUNDED, color=ft.Colors.BLUE)
    else:
        return ft.Icon(name=ft.Icons.COMPUTER_ROUNDED, color=ft.Colors.BLUE)