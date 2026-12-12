# core/styles.py
import flet as ft
from flet import ImageRepeat, ImageFit

# Добавить в существующие стили
image_style = {
    "fit": ImageFit.COVER,
    "repeat": ImageRepeat.NO_REPEAT
}

menubar_style = ft.MenuStyle(
    alignment=ft.alignment.center,
    # bgcolor=Colors.CYAN_ACCENT_400,
    mouse_cursor={
        ft.ControlState.HOVERED: ft.MouseCursor.WAIT,
        ft.ControlState.DEFAULT: ft.MouseCursor.ZOOM_OUT,
    },
)

# === СТИЛИ ТОЧЕК ===
size_usual_point = 5
point_active_paint = ft.Paint(color=ft.Colors.YELLOW, style=ft.PaintingStyle.FILL) # Выделяем точку желтым цветом
point_inactive_paint = ft.Paint(color=ft.Colors.BLACK, style=ft.PaintingStyle.FILL) # Цвет по умолчанию - черный
point_move_paint = ft.Paint(color=ft.Colors.BLUE, style=ft.PaintingStyle.FILL) # Цвет для состояния ready_to_move
# ===================

# === СТИЛИ ЛИНИЙ ===
line_usual_paint = ft.Paint(color=ft.Colors.BLACK, stroke_width=3)
line_selected_paint = ft.Paint(color=ft.Colors.RED, stroke_width=4)
# ===================

# === СТИЛИ ВАЛЬЦОВОК ===
valc_usual_paint = ft.Paint(color=ft.Colors.BLACK, stroke_width=3) # Или BLACK, как было
# ==============================================================

# === ПАРАМЕТРЫ ОТРИСОВКИ (для размеров текста и смещений) ===
# Размеры текста угла (ширина, высота) для приблизительных расчетов
TEXT_ANGLE_SIZE = (30, 20)
# Перпендикулярное смещение текста вальцовки от линии вальцовки (в пикселях)
VALC_TEXT_PERP_OFFSET_PX = 8
# Перпендикулярное смещение самой линии вальцовки от линии детали (в пикселях)
VALC_LINE_PERP_OFFSET_PX = 4
# Базовое смещение для текста длины линии (можно использовать вместо OFFSET_DISTANCE)
TEXT_LENGTH_BASE_OFFSET_PX = 10
# ======================