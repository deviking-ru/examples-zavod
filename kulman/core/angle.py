# core/angle.py
import math
import flet as ft
import flet.canvas as cv
from .point import Point
from .styles import size_usual_point

class Angle:
    def __init__(
        self, 
        intersection_x, 
        intersection_y, 
        start_angle, 
        sweep_angle, 
        external_angle_deg,
        line1,
        line2
    ):
        """
        Класс для хранения и отрисовки угла.
        :param intersection_x: Координата X точки пересечения линий.
        :param intersection_y: Координата Y точки пересечения линий.
        :param start_angle: Начальный угол дуги (в радианах).
        :param sweep_angle: Угол поворота дуги (в радианах).
        :param external_angle_deg: Внешний угол (в градусах).
        :param line1: Первая линия угла.
        :param line2: Вторая линия угла.
        """
        self.id = str(id(self)) # Добавляем ID для сериализации
        self.line1 = line1  # Первая линия угла
        self.line2 = line2  # Вторая линия угла
        self.intersection_x = intersection_x
        self.intersection_y = intersection_y
        self.start_angle = start_angle
        self.sweep_angle = sweep_angle
        self.external_angle_deg = external_angle_deg
        # self.arc = None # Не храним ссылку на shape
        # self.text = None # Не храним ссылку на shape
        self.detal = None  # Ссылка на деталь, будет установлена при добавлении угла

    def calculate_point_from_angle(self, A, B, target_angle_deg, length_BC, direction):
        """Рассчитывает координаты точки с учетом направления дуги."""
        # Вектор BA
        BA = (A[0] - B[0], A[1] - B[1])
        
        # Угол вектора BA
        angle_BA = math.atan2(BA[1], BA[0])
        
        # Учет направления при расчете угла
        angle_offset = direction * math.radians(target_angle_deg)
        
        # Новый угол для BC
        angle_BC = angle_BA + angle_offset
        
        return (
            B[0] + length_BC * math.cos(angle_BC),
            B[1] + length_BC * math.sin(angle_BC)
        )
     
    def update_angle(self, new_angle_deg):
        """Обновляет угол и пересчитывает параметры с детальным логированием."""
        # Логирование начальных параметров
        print("\n" + "="*40)
        print(f"[DEBUG] Начало обновления угла. Текущий угол: {self.external_angle_deg}°")
        
        # 1. Сохраняем исходное направление дуги
        original_direction = 1 if self.sweep_angle >= 0 else -1
        
        # 2. Обновляем угол с сохранением направления
        self.external_angle_deg = new_angle_deg
                

        # Сохраняем старый угол для логов
        old_angle = self.external_angle_deg
        
        self.external_angle_deg = new_angle_deg
        self.sweep_angle = original_direction * math.radians(new_angle_deg)
        
        delta_angle_deg = new_angle_deg - old_angle
        delta_angle_rad = math.radians(delta_angle_deg)
        delta_angle = math.radians(new_angle_deg - old_angle)
        
        print(f"[DEBUG] Запрошенный новый угол: {new_angle_deg}°")
        print(f"[DEBUG] Изменение угла: Δ{delta_angle_deg}° ({delta_angle_rad:.2f} рад)")

        # Получаем связанные точки
        fixed_point = (self.line1.x1, self.line1.y1)
        common_point = (self.line1.x2, self.line1.y2)
        moving_point = (self.line2.x2, self.line2.y2)

        # Логирование геометрии
        print("\n[ГЕОМЕТРИЯ]")
        print(f"Фиксированная точка (A): {fixed_point}")
        print(f"Общая точка (B): {common_point}")
        print(f"Точка для перемещения (C): {moving_point}")
        print(f"Длина BC: {math.hypot(moving_point[0]-common_point[0], moving_point[1]-common_point[1]):.1f} px")

        BC_length = math.hypot(
            moving_point[0] - common_point[0],
            moving_point[1] - common_point[1]
        )

        # Исправленный вызов метода
        new_x, new_y = self.calculate_point_from_angle(
            fixed_point, 
            common_point, 
            self.external_angle_deg, 
            BC_length,
            original_direction  # Передаем направление в расчет
            )
        print("\n[РАСЧЕТ]")
        print(f"Новые координаты точки C: ({new_x:.1f}, {new_y:.1f})")

        # Поиск и обновление точки
        print("\n[ОБНОВЛЕНИЕ ТОЧКИ]")
        point_to_move = self.detal.point_exists(moving_point[0], moving_point[1])
        if point_to_move:
            print(f"Найдена точка: ID {id(point_to_move)}")
            print(f"Старые координаты: ({point_to_move.x}, {point_to_move.y})")
            point_to_move.changes(new_x, new_y)
            print(f"Новые координаты: ({point_to_move.x}, {point_to_move.y})")
        else:
            print(f"[ОШИБКА] Точка {moving_point} не найдена в детали!")

        # Обновление параметров угла
        print("\n[ОБНОВЛЕНИЕ УГЛА]")
        self.external_angle_deg = new_angle_deg
        self.sweep_angle = math.radians(self.external_angle_deg) * (-1 if self.sweep_angle < 0 else 1)
        print(f"Новый внешний угол: {self.external_angle_deg}°")
        print(f"Новый sweep_angle: {self.sweep_angle:.2f} рад")

        # Обновление линий и углов
        print("\n[ОБНОВЛЕНИЕ ДЕТАЛИ]")
        print(f"До компиляции линий: {len(self.detal.lines)} линий")
        self.detal.compile_lines()
        print(f"После компиляции: {len(self.detal.lines)} линий")
        
        print(f"До перерасчета углов: {len(self.detal.angles)} углов")
        self.detal.recalculate_angles()
        print(f"После перерасчета: {len(self.detal.angles)} углов")

        if self.detal and self.detal.canvas:
            # Перерисовка
            print("\n[ВИЗУАЛИЗАЦИЯ]")
            self.detal.draw_detal()
            print("Деталь перерисована")
        
        # if self.detal.canvas:
        #     self.draw(self.detal.canvas.canvas)
        #     print("Угол перерисован")
        
        print("\n[РЕЗУЛЬТАТ]")
        print(f"Успешно обновлено! Новый угол: {self.external_angle_deg}°")
        print("="*40 + "\n")
                                                
    def update_connected_points(self):
        """Обновляет связанные точки в детали."""
        if self.detal:
            intersection_x = self.line1.x2
            intersection_y = self.line1.y2
            
            print(f"Поиск точки для обновления: ({intersection_x}, {intersection_y})")

            point_found = False
            for point in self.detal.points:
                print(f"Проверка точки: ({point.x}, {point.y})")

                if abs(point.x - intersection_x) < 0.01 and abs(point.y - intersection_y) < 0.01:
                    print(f"Точка найдена. Старые координаты: ({point.x}, {point.y})")
                    point.changes(intersection_x, intersection_y)  # Обновляем координаты точки
                    print(f"Точка обновлена. Новые координаты: ({point.x}, {point.y})")
                    point_found = True
                    break

            if not point_found:
                new_point = Point(
                    page=self.detal.page,
                    x=intersection_x,
                    y=intersection_y,
                    radius=size_usual_point
                )
                self.detal.points.append(new_point)
                print(f"Точка не найдена. Создана новая точка: ({new_point.x}, {new_point.y})")

            # Обновляем линии и углы
            self.detal.compile_lines()
            self.detal.recalculate_angles()
            self.detal.draw_detal()  # Перерисовываем деталь
                                                           
    def is_point_near(self, x, y, threshold=25, scale=1.0, offset_x=0, offset_y=0):
        """Проверяет, находится ли точка рядом с углом с учетом масштаба и смещения"""
        # Преобразуем экранные координаты в координаты канваса
        canvas_x = (x - offset_x) / scale
        canvas_y = (y - offset_y) / scale

        # Проверка близости к тексту угла
        mid_angle = self.start_angle + self.sweep_angle / 2
        text_x = self.intersection_x + 30 * 1.5 * math.cos(mid_angle)
        text_y = self.intersection_y + 30 * 1.5 * math.sin(mid_angle)
        distance_to_text = math.hypot(canvas_x - text_x, canvas_y - text_y)

        # Проверка близости к дуге
        distance_to_center = math.hypot(canvas_x - self.intersection_x, canvas_y - self.intersection_y)
        is_near_arc = 20 < distance_to_center < 50

        return distance_to_text < threshold or is_near_arc
    
    def draw(self, canvas):
        """
        Создает и возвращает список объектов flet.canvas для отрисовки угла.
        """
        shapes = []
        
        # Параметры полукруга
        radius = 20  # Радиус полукруга

        # Рисуем полукруг с помощью Arc
        arc = cv.Arc(
            x=self.intersection_x - radius,
            y=self.intersection_y - radius,
            width=2 * radius,
            height=2 * radius,
            start_angle=self.start_angle,
            sweep_angle=self.sweep_angle,
            paint=ft.Paint(
                color=ft.Colors.BLACK,  # Цвет дуги
                stroke_width=2,  # Толщина линии
                style=ft.PaintingStyle.STROKE,  # Стиль рисования (только контур),
            ),
        )
        shapes.append(arc)

        # Вычисляем середину дуги для позиционирования текста
        mid_angle = self.start_angle + self.sweep_angle / 2  # Угол середины дуги
        text_offset = radius * 1.75  # Смещение текста от центра дуги

        # Координаты текста
        text_x = self.intersection_x + text_offset * math.cos(mid_angle)
        text_y = self.intersection_y + text_offset * math.sin(mid_angle)

        # Добавляем текст с углом
        text = cv.Text(
            text_x,  # Позиция текста по X
            text_y,  # Позиция текста по Y
            f"{self.external_angle_deg}°",  # Текст (целое число градусов)
            ft.TextStyle(
                size=12,  # Размер текста
                color=ft.Colors.BLACK,  # Цвет текста
                weight=ft.FontWeight.BOLD,  # Жирный шрифт
            ),
            alignment=ft.alignment.center,  # Выравнивание текста,
        )
        shapes.append(text)
        
        return shapes

    # =================== МЕТОДЫ СЕРИАЛИЗАЦИИ ===================
    
    def to_dict(self):
        """Возвращает угол в виде словаря."""
        return {
            "id": self.id,
            "intersection_x": self.intersection_x,
            "intersection_y": self.intersection_y,
            "start_angle": self.start_angle,
            "sweep_angle": self.sweep_angle,
            "external_angle_deg": self.external_angle_deg,
            # Сохраняем ID линий, а не сами объекты
            "line1_id": self.line1.id if self.line1 else None,
            "line2_id": self.line2.id if self.line2 else None,
        }

    @classmethod
    def from_dict(cls, data, line_id_map):
        """
        Создает угол из словаря.
        :param  Словарь с данными угла.
        :param line_id_map: Словарь {id: объект линии} для восстановления связей.
        :return: Новый экземпляр Angle.
        """
        # Восстанавливаем ссылки на линии по их ID
        line1 = line_id_map.get(data["line1_id"])
        line2 = line_id_map.get(data["line2_id"])
        
        # Создаем экземпляр угла
        angle = cls(
            intersection_x=data["intersection_x"],
            intersection_y=data["intersection_y"],
            start_angle=data["start_angle"],
            sweep_angle=data["sweep_angle"],
            external_angle_deg=data["external_angle_deg"],
            line1=line1,
            line2=line2
        )
        # Устанавливаем ID из данных
        angle.id = data["id"]
        
        return angle
