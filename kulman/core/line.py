# core/line.py
import math
import flet as ft
# Не наследуемся от ft.canvas.Line
# from flet.canvas import Line # Убираем прямое наследование

# Предполагается, что line_usual_paint определен в core/styles.py
# Если нет, определите его тут или импортируйте правильно
# from core.styles import line_usual_paint
# Пример определения, если нужно:
line_usual_paint = ft.Paint(color=ft.Colors.BLACK, stroke_width=3)

class MyLine:
    """
    Класс, представляющий линию с дополнительными атрибутами.
    Не наследуется от ft.canvas.Line.
    """
    def __init__(self, page: ft.Page, x1, y1, x2, y2, name="l", paint=None, nominal_length=0):
        if paint is None:
            paint = line_usual_paint
            
        self.id = str(id(self)) # Уникальный идентификатор линии
        self.page = page
        self.x1 = x1
        self.y1 = y1
        self.x2 = x2
        self.y2 = y2
        self.name = name
        self.paint = paint # Объект ft.Paint
        self.nominal_length = nominal_length
        # --- НОВОЕ: Атрибут для хранения желаемой позиции текста длины ---
        self.length_text_position = 'above' # Значение по умолчанию
        # --- КОНЕЦ НОВОГО ---
        self.point1 = None # Ссылка на первую точку
        self.point2 = None # Ссылка на вторую точку
        self.point1_id = None # ID первой точки для сериализации
        self.point2_id = None # ID второй точки для сериализации
        self.is_modified = False # Флаг модификации
        self.valcs = [] # Список связанных вальцовок

    # --- НОВОЕ: Метод для получения желаемой стороны ---
    def get_desired_text_side(self):
        """Возвращает True, если желаемая сторона - 'краска' (вверх), False - 'грунт' (вниз)."""
        return self.length_text_position == 'above'
    # --- КОНЕЦ НОВОГО ---

    def connect_points(self, point1, point2):
        """Соединяет линию с двумя точками и обновляет её координаты."""
        self.point1 = point1
        self.point2 = point2
        self.point1_id = point1.id if point1 else None
        self.point2_id = point2.id if point2 else None
        
        # --- ИСПРАВЛЕНИЕ: Всегда обновляем координаты линии при соединении с точками ---
        if point1:
            self.x1 = point1.x
            self.y1 = point1.y
        if point2:
            self.x2 = point2.x
            self.y2 = point2.y
        # ---
        
        # Добавляем ссылку на эту линию в точки
        if point1 and self not in point1.connected_lines:
            point1.connected_lines.append(self)
        if point2 and self not in point2.connected_lines:
            point2.connected_lines.append(self)

    def remove_connected_valc(self, valc_to_remove):
        """Удаляет вальцовку из списка связанных вальцовок."""
        if valc_to_remove in self.valcs:
            self.valcs.remove(valc_to_remove)

    def get_angle_at_intersection(self, other_line):
        """Вычисляет угол между двумя пересекающимися линиями."""
        # Векторы направления линий
        dx1 = self.x2 - self.x1
        dy1 = self.y2 - self.y1
        dx2 = other_line.x2 - other_line.x1
        dy2 = other_line.y2 - other_line.y1

        # Скалярное произведение и длины векторов
        dot_product = dx1 * dx2 + dy1 * dy2
        magnitude1 = math.hypot(dx1, dy1)
        magnitude2 = math.hypot(dx2, dy2)

        if magnitude1 == 0 or magnitude2 == 0:
            return 0  # Или другое значение по умолчанию

        # Косинус угла
        dot_product = max(-1, min(1, dot_product / (magnitude1 * magnitude2)))

        # Вычисляем угол в радианах и преобразуем в градусы
        angle_rad = math.acos(dot_product)
        angle_deg = math.degrees(angle_rad)

        return angle_deg

    def changes(self, x1, y1, x2, y2):
        """Изменяет координаты линии."""
        self.x1 = x1
        self.y1 = y1
        self.x2 = x2
        self.y2 = y2
        self.is_modified = True

    def changes_nominal_length(self, new_length):
        """Изменяет номинальную длину линии."""
        self.nominal_length = new_length
        self.is_modified = True
        # Предполагается, что self.detal будет установлен где-то выше, например, в Detal.add_line
        # if hasattr(self, 'detal'):
        #     self.detal.draw_detal()

    def draw(self, canvas):
        """
        Создает и возвращает объект ft.canvas.Line для отрисовки на канвасе.
        Не добавляет его в canvas.shapes автоматически.
        """
        line_shape = ft.canvas.Line(
            x1=self.x1,
            y1=self.y1,
            x2=self.x2,
            y2=self.y2,
            paint=self.paint,
        )
        return line_shape

    def get_text_position(self, offset=10):
        """Вычисляет позицию для текста длины линии."""
        mid_x = (self.x1 + self.x2) / 2
        mid_y = (self.y1 + self.y2) / 2
        dx = self.x2 - self.x1
        dy = self.y2 - self.y1
        length = math.hypot(dx, dy)
        if length == 0:
            angle_deg = 0
        else:
            angle_deg = math.degrees(math.atan2(dy, dx))
            # Ограничиваем угол для читаемости текста
            if angle_deg > 90:
                angle_deg -= 180
            elif angle_deg < -90:
                angle_deg += 180
        # Смещение перпендикулярно линии
        if length == 0:
            perp_dx, perp_dy = 0, -offset
        else:
            perp_dx = -dy / length * offset
            perp_dy = dx / length * offset
            
        text_x = mid_x + perp_dx
        text_y = mid_y + perp_dy
        return text_x, text_y, angle_deg

    def calculate_length(self):
        """Вычисляет длину линии."""
        return math.hypot(self.x2 - self.x1, self.y2 - self.y1)

    def to_dict(self):
        """Возвращает линию в виде словаря."""
        # Сохраняем paint как словарь
        paint_data = {
            "color": str(self.paint.color), # Преобразуем в строку
            "stroke_width": self.paint.stroke_width,
            "style": str(self.paint.style) # Преобразуем стиль в строку для сериализации
        }
        return {
            "id": self.id,
            "x1": self.x1,
            "y1": self.y1,
            "x2": self.x2,
            "y2": self.y2,
            "name": self.name,
            "paint": paint_data, # Сохраняем paint как словарь
            "nominal_length": self.nominal_length,
            "is_modified": self.is_modified,
            "point1_id": self.point1_id,
            "point2_id": self.point2_id,
            # --- НОВОЕ: Сериализуем length_text_position ---
            "length_text_position": self.length_text_position,
            # --- КОНЕЦ НОВОГО ---
        }

    @classmethod
    def from_dict(cls, page, data):
        """Создает линию из словаря."""
        # Восстанавливаем объект ft.Paint из словаря данных
        paint_data = data.get("paint", {})
        
        # Обработка строки цвета и стиля при десериализации
        # color_str = paint_data.get("color", ft.Colors.BLACK)
        # Попробуем напрямую использовать строку цвета, если она в правильном формате
        color_val = paint_data.get("color", ft.Colors.BLACK)
        if isinstance(color_val, str):
            # Проверим, если это стандартный цвет Flet
            if hasattr(ft.Colors, color_val.upper()):
                color = getattr(ft.Colors, color_val.upper())
            else:
                # Иначе используем строку как есть (Flet может сам преобразовать)
                color = color_val
        else:
            color = color_val
            
        # Обработка стиля
        style_str = paint_data.get("style", "Stroke")
        if "FILL" in style_str.upper():
            paint_style = ft.PaintingStyle.FILL
        elif "STROKE" in style_str.upper():
            paint_style = ft.PaintingStyle.STROKE
        else:
            paint_style = ft.PaintingStyle.STROKE
            
        paint = ft.Paint(
            color=color,
            stroke_width=paint_data.get("stroke_width", 3),
            style=paint_style,
        )
        
        line = cls(
            page=page,
            x1=data["x1"],
            y1=data["y1"],
            x2=data["x2"],
            y2=data["y2"],
            name=data.get("name", "line_default"),
            paint=paint,
            nominal_length=data.get("nominal_length", 0),
        )
        line.id = data["id"]
        line.is_modified = data.get("is_modified", False)
        line.point1_id = data.get("point1_id")
        line.point2_id = data.get("point2_id")
        # --- НОВОЕ: Десериализуем length_text_position ---
        line.length_text_position = data.get("length_text_position", 'above') # Значение по умолчанию
        # --- КОНЕЦ НОВОГО ---
        return line

    def add_connected_valc(self, valc):
        """Добавляет вальцовку в список связанных вальцовок."""
        if valc not in self.valcs:
            self.valcs.append(valc)
