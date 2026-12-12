# core/valc.py
import math
import flet as ft
import flet.canvas as cv

# --- ИМПОРТ СТИЛЕЙ И ПАРАМЕТРОВ ОТРИСОВКИ из styles.py ---
try:
    from .styles import VALC_COLOR, VALC_STROKE_WIDTH, VALC_TEXT_SIZE, VALC_TEXT_PERP_OFFSET_PX, VALC_LINE_PERP_OFFSET_PX
except ImportError:
    print("Предупреждение: Стили для вальцовок не найдены в core/styles.py. Используются значения по умолчанию.")
    # Резервные значения на случай, если styles.py не найден или не содержит нужных констант
    VALC_COLOR = ft.Colors.BLACK  # Цвет для всех вальцовок
    VALC_STROKE_WIDTH = 2         # Толщина линии вальцовки
    VALC_TEXT_SIZE = 10           # Размер шрифта текста
    VALC_TEXT_PERP_OFFSET_PX = 8 # Перпендикулярное смещение текста от линии вальцовки (в пикселях)
    VALC_LINE_PERP_OFFSET_PX = 4  # Перпендикулярное смещение самой линии вальцовки от линии детали (в пикселях)
# ----------------------------------------------------------

class Valc:
    def __init__(self, page, line, valc_type="paint", valc_length=10.0, position="start"):
        """
        :param page: Страница Flet.
        :param line: Линия, к которой прикреплена вальцовка.
        :param valc_type: Тип вальцовки ("paint" - по краске, "primer" - по грунту).
        :param valc_length: Длина вальцовки в миллиметрах.
        :param position: Позиция на линии ("start" или "end").
        """
        self.page = page
        self.line = line
        self.valc_type = valc_type  # "paint" или "primer"
        self.valc_length = valc_length
        self.position = position  # "start" или "end"
        self.id = str(id(self))
        # Добавляем ссылку на эту вальцовку в линию
        if self not in line.valcs:
            line.valcs.append(self)

    def get_end_point_on_line(self):
        """Определяет координаты точки на КРАЮ линии детали."""
        if self.position == "start":
            return self.line.x1, self.line.y1 # НАЧАЛО линии детали
        else:  # self.position == "end"
            return self.line.x2, self.line.y2 # КОНЕЦ линии детали

    def get_direction_vector(self):
        """Вычисляет нормализованный вектор направления линии."""
        dx = self.line.x2 - self.line.x1
        dy = self.line.y2 - self.line.y1
        length = math.hypot(dx, dy)
        if length == 0:
            return 0, 0
        return dx / length, dy / length

    def get_perpendicular_vector(self):
        """Вычисляет нормализованный вектор, перпендикулярный линии, направленный ВВЕРХ (в сторону уменьшения Y)."""
        # Получаем вектор направления линии (от точки 1 к точке 2)
        dx = self.line.x2 - self.line.x1
        dy = self.line.y2 - self.line.y1

        # Поворот на 90 градусов против часовой стрелки (в системе координат с Y вниз)
        perp_x = -dy
        perp_y = dx

        # Нормализация
        length = math.sqrt(perp_x**2 + perp_y**2)
        if length > 0:
            perp_x /= length
            perp_y /= length

        # --- ГАРАНТИЯ НАПРАВЛЕНИЯ ВВЕРХ ---
        # Вектор (0, -1) — это направление "вверх".
        # Если скалярное произведение с (0, -1) положительно, то он уже направлен вверх.
        # Если отрицательно — развернём его.
        # Скалярное произведение с (0, -1) будет 0*perp_x + (-1)*perp_y = -perp_y
        # Мы хотим, чтобы вектор был направлен вверх, т.е. в сторону уменьшения Y.
        # Если perp_y < 0, то он направлен вверх.
        # Если perp_y > 0, то он направлен вниз.
        if perp_y > 0:  # Направлен вниз, разворачиваем
            perp_x = -perp_x
            perp_y = -perp_y
        # --- КОНЕЦ ГАРАНТИИ ---

        return perp_x, perp_y

    def draw(self, canvas):
        """
        Создает и добавляет объекты flet.canvas для отрисовки вальцовки на канвас.
        (Совместимо с вызовом в Detal.draw_detal)
        :param canvas: Холст Flet (flet.canvas.Canvas).
        """
        if not canvas or not hasattr(canvas, 'shapes'):
             print("Ошибка: Неверный объект canvas в Valc.draw")
             return

        try:
            # --- 1. Получаем базовую точку и векторы ---
            # Точка на краю линии детали (начало или конец)
            anchor_x, anchor_y = self.get_end_point_on_line()
            # Вектор направления линии (единичный)
            dir_dx, dir_dy = self.get_direction_vector()
            # Вектор перпендикулярный линии, направленный "вверх" (единичный)
            perp_dx, perp_dy = self.get_perpendicular_vector()

            # --- 2. Определяем перпендикулярное смещение ---
            # Выбираем смещение в зависимости от типа вальцовки
            # Для "по краске" (paint) - вверх (-), для "по грунту" (primer) - вниз (+)
            perp_sign = 1 if self.valc_type == "paint" else -1
            perp_offset = perp_sign * VALC_LINE_PERP_OFFSET_PX

            # --- 3. Рассчитываем координаты линии вальцовки ---
            # Начало и конец линии вальцовки
            # Для "start": начинается в anchor (x1,y1) и идет ВПРАВО на длину
            # Для "end": начинается в anchor (x2,y2) и идет ВЛЕВО на длину
            if self.position == "start":
                # Вектор направления уже указывает от x1 к x2
                start_x = anchor_x
                start_y = anchor_y
                end_x = anchor_x + dir_dx * self.valc_length
                end_y = anchor_y + dir_dy * self.valc_length
            else: # self.position == "end"
                # Вектор направления указывает от x1 к x2, инвертируем для движения влево
                start_x = anchor_x
                start_y = anchor_y
                end_x = anchor_x - dir_dx * self.valc_length
                end_y = anchor_y - dir_dy * self.valc_length

            # --- 4. Применяем перпендикулярное смещение ---
            # Смещаем всю линию вальцовки перпендикулярно
            start_x += perp_dx * perp_offset
            start_y += perp_dy * perp_offset
            end_x += perp_dx * perp_offset
            end_y += perp_dy * perp_offset

            # --- 5. Определяем цвет и рисуем линию ---
            color = VALC_COLOR

            line_shape = cv.Line(
                x1=start_x,
                y1=start_y,
                x2=end_x,
                y2=end_y,
                paint=ft.Paint(color=color, stroke_width=VALC_STROKE_WIDTH),
            )
            canvas.shapes.append(line_shape) # ДОБАВЛЯЕМ в canvas.shapes

            # --- 6. Добавляем текст с длиной ---
            # Позиционируем текст рядом с вальцовкой, тоже со смещением
            mid_x = (start_x + end_x) / 2
            mid_y = (start_y + end_y) / 2
            # Смещаем текст перпендикулярно к вальцовке (в том же направлении, что и сама вальцовка)
            text_x = mid_x + perp_dx * VALC_TEXT_PERP_OFFSET_PX * perp_sign
            text_y = mid_y + perp_dy * VALC_TEXT_PERP_OFFSET_PX * perp_sign

            # Угол поворота текста (такой же как у линии вальцовки/линии детали)
            angle_deg = math.degrees(math.atan2(dir_dy, dir_dx))
            # Ограничиваем угол для лучшей читаемости
            if angle_deg > 90:
                angle_deg -= 180
            elif angle_deg < -90:
                angle_deg += 180

            text_shape = cv.Text(
                text_x,
                text_y,
                f"{int(self.valc_length)} mm",
                ft.TextStyle(size=VALC_TEXT_SIZE, color=color),
                alignment=ft.alignment.center,
                rotate=math.radians(angle_deg), # <-- Поворот текста
            )
            canvas.shapes.append(text_shape) # ДОБАВЛЯЕМ в canvas.shapes

        except Exception as e:
            print(f"Ошибка в Valc.draw: {e}")

    def to_dict(self):
        """Возвращает вальцовку в виде словаря."""
        return {
            "id": self.id,
            "line_id": self.line.id if self.line else None,
            "valc_type": self.valc_type,
            "valc_length": self.valc_length,
            "position": self.position,
        }

    @classmethod
    def from_dict(cls, page, data, line_id_map):
        """
        Создает вальцовку из словаря.
        :param page: Страница Flet.
        :param  Словарь с данными вальцовки.
        :param line_id_map: Словарь {id: объект линии} для восстановления связей.
        :return: Новый экземпляр Valc или None.
        """
        # Восстанавливаем ссылку на линию по её ID
        line = line_id_map.get(data["line_id"])

        if not line:
            # Если линия не найдена, логируем предупреждение и возвращаем None
            print(f"WARNING: Line with id {data['line_id']} not found for valc {data['id']}")
            return None

        # Создаем экземпляр вальцовки
        valc = cls(
            page=page,
            line=line,
            valc_type=data.get("valc_type", "paint"),
            valc_length=data.get("valc_length", 10.0),
            position=data.get("position", "start")
        )
        # Устанавливаем ID из данных
        valc.id = data["id"]
        
        # *** ДОБАВЛЕНО: Убедимся, что вальцовка добавлена в список valcs линии ***
        if valc.line and valc not in valc.line.valcs:
            valc.line.valcs.append(valc)
        # ***
        
        return valc
