# views/grid_canvas.py
import flet as ft
import flet.canvas as cv

class GridCanvas(ft.Stack):
    def __init__(self, page: ft.Page, grid_params: dict):
        super().__init__(expand=True)
        self.page = page
        self.block_width = grid_params["block_width"]  # Размеры блоков сетки
        self.block_height = grid_params["block_height"]
        self.width = page.width
        self.height = page.height

        # Контейнер для холста с поддержкой трансформации
        self.canvas_container = ft.Container(
            content=ft.Stack([
                cv.Canvas(expand=True),  # Основной холст для рисования
            ]),
            expand=True,
            left=0,
            top=0,
        )

        # Инициализация фона с сеткой
        self.background = ft.Stack()

        # Обработчик жестов (GestureDetector)
        self.gesture_detector = ft.GestureDetector(expand=True)

        # Добавляем элементы в стек
        self.controls = [
            self.background,          # Первый слой: сетка
            self.canvas_container,    # Второй слой: холст
            self.gesture_detector     # Третий слой: обработчик жестов
        ]

        # Доступ к холсту
        self.canvas = self.canvas_container.content.controls[0]

        # Атрибут для хранения фигуры стрелки
        self.arrow_shape = None

    def draw_arrow_indicator(self):
        """Рисует маленькую стрелку, направленную вниз (острие вниз), на холсте."""
        # Координаты "основания" стрелки (теперь наверху)
        arrow_base_left_x = self.width / 2 - 10
        arrow_base_right_x = self.width / 2 + 10
        arrow_base_y = 60  # Выше (ближе к верхней панели)

        # Координаты вершины стрелки (теперь внизу, острый угол)
        arrow_top_x = self.width / 2
        arrow_top_y = arrow_base_y + 20  # Ниже основания (~20px высота)

        # Рисуем треугольник: левое основание, правое основание, вершина (острие вниз), замыкаем
        arrow_path = cv.Path(
            paint=ft.Paint(
                color=ft.Colors.BLACK,  # Заливка чёрного цвета
                style=ft.PaintingStyle.FILL,  # Заливать треугольник
            ),
            elements=[
                cv.Path.MoveTo(x=arrow_base_left_x, y=arrow_base_y),
                cv.Path.LineTo(x=arrow_base_right_x, y=arrow_base_y),
                cv.Path.LineTo(x=arrow_top_x, y=arrow_top_y),
                cv.Path.Close(),
            ],
        )

        # Очищаем предыдущую стрелку, если она была
        if self.arrow_shape and self.arrow_shape in self.canvas.shapes:
            self.canvas.shapes.remove(self.arrow_shape)

        # Устанавливаем новую фигуру стрелки
        self.arrow_shape = arrow_path
        # Добавляем треугольник в фигуры холста
        self.canvas.shapes.append(self.arrow_shape)
        # Обновляем холст ТОЛЬКО если он уже на странице
        if hasattr(self.canvas, '_Control__page') and self.canvas._Control__page is not None:
            self.canvas.update()
            
    def update_size(self, width, height):
        """Обновляет размеры холста и сетку."""
        if width <= 0 or height <= 0:
            return

        # Верхняя панель и прочие элементы занимают около 50 пикселей высоты
        top_padding = 110  # высота верхней панели
        side_padding = 11  # боковые отступы

        # Обновляем размеры холста
        self.canvas_container.width = width
        self.canvas_container.height = height

        # Очищаем старое содержимое сетки
        self.background.controls.clear()

        # Добавляем новые блоки сетки
        cols = int(width // self.block_width)*2 + 1
        rows = int(height // self.block_height)*2 + 1

        for row in range(rows):
            for col in range(cols):
                self.background.controls.append(
                    ft.Container(
                        content=ft.Image(
                            src="img/block_65x65.jpg",
                            width=self.block_width,
                            height=self.block_height,
                            fit=ft.ImageFit.NONE,
                        ),
                        left=col * self.block_width,
                        top=row * self.block_height,
                    )
                )

        self.draw_arrow_indicator()

    def add_gesture_detector(self, detector: ft.GestureDetector):
        """Меняет обработчик жестов."""
        self.controls[2] = detector
        if self.page and self in self.page.controls:
            self.update()

    def center_content(self):
        """
        Центрирует содержимое холста.
        """
        if not hasattr(self.page, "detal"):
            print("center_content: нет объекта detal на странице")
            return
        
        # Призываем внутреннюю процедуру центрирования деталей
        self.page.detal.center_content()

        # Перерисовываем стрелку поверх центрированного содержимого
        self.draw_arrow_indicator()

    def add_shape(self, shape):
        """Добавляет фигуру на холст."""
        self.canvas.shapes.append(shape)
        self.canvas.update()

    def clear_shapes(self):
        """Очищает все фигуры на холсте."""
        # Очищаем все, кроме стрелки
        if self.arrow_shape:
            shapes_to_keep = [self.arrow_shape]
        else:
            shapes_to_keep = []
        self.canvas.shapes = shapes_to_keep
        self.canvas.update()

    def get_available_canvas_size(self):
        """Возвращает доступные размеры холста (ширину и высоту)."""
        # Учтем возможное наличие панели инструментов и других элементов
        top_margin = 120  # высота верхней панели
        side_margin = 10  # боковые отступы

        canvas_width = self.width - 2 * side_margin
        canvas_height = self.height - top_margin - side_margin

        return canvas_width, canvas_height