# core/centr.py
import flet as ft
import flet.canvas as cv

# Параметры отрисовки креста
CENTER_CROSS_COLOR = ft.Colors.BLUE
CENTER_CROSS_LENGTH = 40  # Длина каждой линии креста (в пикселях)
CENTER_CROSS_WIDTH = 2    # Толщина линии

class CenterCross:
    def __init__(self, x=0, y=0):
        self.x = x
        self.y = y
        self.id = "center_cross"  # Уникальный ID для идентификации
        self.h_line = None
        self.v_line = None
        self._create_shapes()

    def _create_shapes(self):
        """Создает объекты линий для отрисовки креста."""
        half_length = CENTER_CROSS_LENGTH / 2

        # Горизонтальная линия
        self.h_line = cv.Line(
            x1=self.x - half_length,
            y1=self.y,
            x2=self.x + half_length,
            y2=self.y,
            paint=ft.Paint(
                color=CENTER_CROSS_COLOR,
                stroke_width=CENTER_CROSS_WIDTH,
                style=ft.PaintingStyle.STROKE
            )
        )

        # Вертикальная линия
        self.v_line = cv.Line(
            x1=self.x,
            y1=self.y - half_length,
            x2=self.x,
            y2=self.y + half_length,
            paint=ft.Paint(
                color=CENTER_CROSS_COLOR,
                stroke_width=CENTER_CROSS_WIDTH,
                style=ft.PaintingStyle.STROKE
            )
        )

    def update_position(self, x, y):
        """Обновляет координаты креста."""
        self.x = x
        self.y = y
        half_length = CENTER_CROSS_LENGTH / 2

        # Обновляем координаты линий
        self.h_line.x1 = self.x - half_length
        self.h_line.y1 = self.y
        self.h_line.x2 = self.x + half_length
        self.h_line.y2 = self.y

        self.v_line.x1 = self.x
        self.v_line.y1 = self.y - half_length
        self.v_line.x2 = self.x
        self.v_line.y2 = self.y + half_length

    def get_shapes(self):
        """Возвращает список фигур (линии) для добавления на канвас."""
        return [self.h_line, self.v_line]

    def add_to_canvas(self, canvas):
        """Добавляет фигуры креста на указанный канвас."""
        if not canvas or not hasattr(canvas, 'shapes'):
            print("Ошибка: Неверный объект canvas в CenterCross.add_to_canvas")
            return

        shapes = self.get_shapes()
        for shape in shapes:
            canvas.shapes.append(shape)

    def remove_from_canvas(self, canvas):
        """Удаляет фигуры креста с указанного канваса."""
        if not canvas or not hasattr(canvas, 'shapes'):
            print("Ошибка: Неверный объект canvas в CenterCross.remove_from_canvas")
            return

        # Находим и удаляем только те фигуры, которые принадлежат этому крестику
        shapes_to_remove = self.get_shapes()
        canvas.shapes = [shape for shape in canvas.shapes if shape not in shapes_to_remove]