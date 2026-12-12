# core/detal.py
import flet as ft
import math
import json
from flet.canvas import Canvas
import flet.canvas as cv
from utils.core import create_uuid
from .point import Point
from .line import MyLine
from .angle import Angle
from .valc import Valc
from utils.views import show_snackbar
import logging

# --- ИМПОРТ СТИЛЕЙ И ПАРАМЕТРОВ ОТРИСОВКИ из styles.py ---
# Добавляем VALC_LINE_PERP_OFFSET_PX к существующим импортам из styles
try:
    from .styles import TEXT_ANGLE_SIZE, VALC_TEXT_PERP_OFFSET_PX, VALC_LINE_PERP_OFFSET_PX
except ImportError:
    print("Предупреждение: Стили для детали не найдены в core/styles.py. Используются значения по умолчанию.")
    # Резервные значения на случай, если styles.py не найден или не содержит нужных констант
    TEXT_ANGLE_SIZE = (30, 20)
    VALC_TEXT_PERP_OFFSET_PX = 8
    VALC_LINE_PERP_OFFSET_PX = 4  # <-- Добавляем резервное значение и здесь
# ----------------------------------------------------------

logger = logging.getLogger(__name__)

class Detal:
    def __init__(
        self,
        page: ft.Page,
        canvas,
        ral_color="RAL 7024",
        shtrips_length=2000,
        shtrips_width=312,
        detal_width=312,
        thickness=0.45,
    ):
        self.page = page
        self.canvas = canvas  # Сохраняем канвас
        self.ral_color = ral_color  # Цвет по умолчанию (Графитово-серый)
        self.shtrips_length = shtrips_length # Длина штрипсы
        self.shtrips_width = shtrips_width # Ширина заготовки
        self.detal_width = detal_width # Ширина готовой детали
        self.thickness = thickness # Толщина металла 
        self.uuid = create_uuid()
        self.name = "Неименованная деталь"
        self.lines = list() # Список линий
        self.points = list() # Список точек
        self.valcs = []  # Список вальцовок
        self.lines_length = list()
        self.history = []  # Стек для хранения истории изменений
        self.redo_history = []  # Стек для Redo
        self.angles = []  # Список для хранения углов
        self.save_state()  # Сохраняем начальное состояние
        self.debug_mode = False

    def save_state(self):
        """Сохраняет текущее состояние с учетом нескольких вальцовок на линии"""
        print("\n=== SAVE STATE ===")
        print(f"Points count: {len(self.points)}")
        print(f"Lines count: {len(self.lines)}")
        print(f"Valcs count: {len(self.valcs)}")
        print(f"Angles count: {len(self.angles)}")
        
        # Логируем информацию о вальцовках с новым атрибутом position
        for i, valc in enumerate(self.valcs, 1):
            print(f"Valc {i}: line_id={valc.line.id if valc.line else 'None'}, "
                f"type={valc.valc_type}, length={valc.valc_length}, "
                f"position={valc.position}")

        state = {
            "points": [point.to_dict() for point in self.points],
            "lines": [line.to_dict() for line in self.lines],
            "angles": [angle.to_dict() for angle in self.angles],
            "valcs": [valc.to_dict() for valc in self.valcs], # Используем to_dict из Valc
        }
        self.history.append(state)
        self.redo_history.clear()
        
        print(f"State saved. History size: {len(self.history)}")
        print("=================\n")
                          
    def clear_canvas(self):
        """Очищает содержимое детали и вызывает очистку холста, сохраняя стрелку."""
        # Очищаем точки и линии
        self.points.clear()
        self.lines.clear()
        self.angles.clear()
        self.valcs.clear()

        # Очищаем историю изменений
        # self.history.clear()
        # self.redo_history.clear()

        # # Сохраняем начальное состояние
        # self.save_state()

        # ИСПОЛЬЗУЕМ метод clear_shapes из GridCanvas, который сохраняет стрелку
        if self.canvas: # self.canvas это GridCanvas
            try:
                # Вызываем метод clear_shapes у GridCanvas (self.canvas)
                self.canvas.clear_shapes()
            except AttributeError as e:
                print(f"Ошибка при вызове clear_shapes у GridCanvas: {e}")
                # На всякий случай, если метода не окажется, можно сделать fallback
                # Но в нормальной ситуации он должен быть
                if hasattr(self.canvas, 'canvas') and hasattr(self.canvas.canvas, 'shapes'):
                    # Если стрелка была, сохраним её
                    arrow_to_keep = getattr(self.canvas, 'arrow_shape', None)
                    if arrow_to_keep:
                        self.canvas.canvas.shapes = [arrow_to_keep]
                    else:
                        self.canvas.canvas.shapes.clear()
                    self.canvas.canvas.update()

        # self.page.update() # Обновление страницы не требуется, так как GridCanvas.update уже обновляет
        print("Canvas cleared via GridCanvas.clear_shapes. Arrow preserved. All points, lines, and history removed.")
    
    def undo(self):
        """Откатывает последнее изменение."""
        print("\n=== UNDO OPERATION ===")
        print(f"History size before undo: {len(self.history)}")
        print(f"Redo history size before undo: {len(self.redo_history)}")
        
        if len(self.history) > 1:
            # Сохраняем текущее состояние в стек Redo
            current_state = {
                "points": [point.to_dict() for point in self.points],
                "lines": [line.to_dict() for line in self.lines],
                "angles": [angle.to_dict() for angle in self.angles],
                "valcs": [valc.to_dict() for valc in self.valcs],
            }
            self.redo_history.append(current_state)
            print("Current state saved to redo history")

            # Восстанавливаем предыдущее состояние
            self.history.pop()
            previous_state = self.history[-1]
            print(f"Restoring state from history. New history size: {len(self.history)}")

            # Восстанавливаем точки
            self.points = []
            point_id_map = {}
            for data in previous_state["points"]:
                if 'id' not in data:
                    data['id'] = str(id(data))
                point = Point.from_dict(self.page, data)
                if point:
                    point.detal = self # Устанавливаем ссылку на деталь
                    self.points.append(point)
                    point_id_map[data['id']] = point.id
                    print(f"Restored point {point.id} (original id: {data['id']})")
                else:
                   print(f"ERROR: Failed to restore point from {data}")
            print(f"Restored {len(self.points)} points")

            # Восстанавливаем линии
            self.lines = []
            line_id_map = {}
            for line_data in previous_state["lines"]:
                if 'id' not in line_data:
                    line_data['id'] = str(id(line_data))
                
                line_data_copy = line_data.copy()
                if 'point1_id' in line_data_copy:
                    line_data_copy['point1_id'] = point_id_map.get(line_data_copy['point1_id'], line_data_copy.get('point1_id'))
                if 'point2_id' in line_data_copy:
                    line_data_copy['point2_id'] = point_id_map.get(line_data_copy['point2_id'], line_data_copy.get('point2_id'))
                
                line = MyLine.from_dict(self.page, line_data_copy)
                if line:
                    line.detal = self # Устанавливаем ссылку на деталь
                    self.lines.append(line)
                    line_id_map[line_data['id']] = line # Сохраняем объект линии, а не только ID
                    print(f"Restored line {line.id} (original id: {line_data['id']}) with points: {line.point1_id} - {line.point2_id}")
                else:
                   print(f"ERROR: Failed to restore line from {line_data}")

            # Восстанавливаем связи между точками и линиями
            connection_errors = 0
            for line in self.lines:
                try:
                    if hasattr(line, 'point1_id') and hasattr(line, 'point2_id'):
                        line.point1 = next((p for p in self.points if hasattr(p, 'id') and p.id == line.point1_id), None)
                        line.point2 = next((p for p in self.points if hasattr(p, 'id') and p.id == line.point2_id), None)
                        if line.point1 and line.point2:
                            # --- ИСПРАВЛЕНИЕ: Обновляем координаты линии после восстановления точек ---
                            line.x1, line.y1 = line.point1.x, line.point1.y
                            line.x2, line.y2 = line.point2.x, line.point2.y
                            # ---
                            line.connect_points(line.point1, line.point2)
                            print(f"Connected line {line.id} to points {line.point1.id} and {line.point2.id}")
                        else:
                            print(f"WARNING: Could not find points for line {line.id}")
                            connection_errors += 1
                    else:
                         print(f"WARNING: Line {line.id if hasattr(line, 'id') else 'N/A'} missing point IDs in restored object")
                         connection_errors += 1
                except Exception as e:
                     print(f"Error connecting points for line {line.id if hasattr(line, 'id') else 'N/A'}: {e}")
                     connection_errors += 1
            if connection_errors:
                print(f"WARNING: Total connection errors: {connection_errors}")

            # Восстанавливаем углы
            self.angles = []
            for angle_data in previous_state.get("angles", []):
                try:
                    # Используем метод from_dict объекта Angle
                    angle = Angle.from_dict(angle_data, line_id_map) # Передаем line_id_map
                    if angle:
                        angle.detal = self # Устанавливаем ссылку на деталь
                        self.angles.append(angle)
                        print(f"Restored angle {angle.id}")
                    else:
                       print(f"WARNING: Angle.from_dict returned None for data {angle_data.get('id', 'N/A')}")
                except Exception as e:
                    print(f"Error restoring angle {angle_data.get('id', 'N/A')}: {e}")

            # --- ИСПРАВЛЕНИЕ ВОССТАНОВЛЕНИЯ ВАЛЬЦОВОК ---
            # Восстанавливаем вальцовки с учетом новых ID линий
            self.valcs = []
            valc_restored = 0
            valc_skipped = 0
            for valc_data in previous_state.get("valcs", []):
                try:
                    # Используем метод from_dict объекта Valc, передавая line_id_map
                    # line_id_map должен содержать {старый_id_линии: объект_линии}
                    valc = Valc.from_dict(self.page, valc_data, line_id_map)
                    if valc:
                        # ВАЖНО: Устанавливаем ссылку на деталь и добавляем в список
                        valc.detal = self
                        self.valcs.append(valc)
                        # Также добавляем ссылку в саму линию (на всякий случай)
                        if valc.line and valc not in valc.line.valcs:
                             valc.line.valcs.append(valc)
                        valc_restored += 1
                        print(f"Restored valc {valc.id} on line {valc.line.id if valc.line else 'None'}")
                    else:
                        print(f"WARNING: Valc.from_dict returned None for data {valc_data}")
                        valc_skipped += 1
                except Exception as e:
                    print(f"Error restoring valc {valc_data.get('id', 'N/A')}: {e}")
                    valc_skipped += 1
            print(f"Valcs restored: {valc_restored}, skipped: {valc_skipped}")
            # --- КОНЕЦ ИСПРАВЛЕНИЯ ---

            # self.recalculate_angles() # Не пересчитываем углы, восстанавливаем их из истории
            self.draw_detal()
            print("Undo completed successfully")
        else:
            print("Nothing to undo - only initial state remains")
        print("=================\n")
        
    def redo(self):
        """Повторяет последнее отменённое действие."""
        print("\n=== REDO OPERATION ===")
        print(f"History size before redo: {len(self.history)}")
        print(f"Redo history size before redo: {len(self.redo_history)}")
        
        if self.redo_history:
            # Сохраняем текущее состояние в стек Undo
            current_state = {
                "points": [point.to_dict() for point in self.points],
                "lines": [line.to_dict() for line in self.lines],
                "angles": [angle.to_dict() for angle in self.angles],
                "valcs": [valc.to_dict() for valc in self.valcs],
            }
            self.history.append(current_state)
            print("Current state saved to undo history")

            # Восстанавливаем состояние из стека Redo
            redo_state = self.redo_history.pop()
            print(f"Restoring state from redo history. New redo history size: {len(self.redo_history)}")

            # Восстанавливаем точки
            self.points = []
            point_id_map = {}
            for data in redo_state["points"]:
                if 'id' not in data:
                    data['id'] = str(id(data))
                point = Point.from_dict(self.page, data)
                if point:
                    point.detal = self # Устанавливаем ссылку на деталь
                    self.points.append(point)
                    point_id_map[data['id']] = point.id
                    print(f"Restored point {point.id} (original id: {data['id']})")
                else:
                    print(f"ERROR: Failed to restore point from {data}")
            print(f"Restored {len(self.points)} points")

            # Восстанавливаем линии
            self.lines = []
            line_id_map = {} # Словарь для связи старых и новых ID линий
            for line_data in redo_state["lines"]:
                try:
                    # Создаем копию данных линии с обновленными ID точек
                    line_data_copy = line_data.copy()
                    if 'point1_id' in line_data_copy and line_data_copy['point1_id']:
                        line_data_copy['point1_id'] = point_id_map.get(line_data_copy['point1_id'], line_data_copy['point1_id'])
                    if 'point2_id' in line_data_copy and line_data_copy['point2_id']:
                        line_data_copy['point2_id'] = point_id_map.get(line_data_copy['point2_id'], line_data_copy['point2_id'])
                    
                    line = MyLine.from_dict(self.page, line_data_copy)
                    if line:
                        line.detal = self # Устанавливаем ссылку на деталь
                        self.lines.append(line)
                        line_id_map[line_data['id']] = line # Сохраняем объект линии
                        print(f"Restored line {line.id} (original id: {line_data['id']}) with points: {line.point1_id} - {line.point2_id}")
                    else:
                       print(f"ERROR: Failed to restore line from {line_data}")
                except Exception as e:
                    print(f"Error restoring line {line_data.get('id', 'N/A')}: {e}")

            # Восстанавливаем связи между точками и линиями
            connection_errors = 0
            for line in self.lines:
                try:
                    if line.point1_id and line.point2_id:
                        line.point1 = next((p for p in self.points if p.id == line.point1_id), None)
                        line.point2 = next((p for p in self.points if p.id == line.point2_id), None)
                        if line.point1 and line.point2:
                            # --- ИСПРАВЛЕНИЕ: Обновляем координаты линии после восстановления точек ---
                            line.x1, line.y1 = line.point1.x, line.point1.y
                            line.x2, line.y2 = line.point2.x, line.point2.y
                            # ---
                            line.connect_points(line.point1, line.point2)
                            print(f"Connected line {line.id} to points {line.point1.id} and {line.point2.id}")
                        else:
                            print(f"WARNING: Could not find points for line {line.id}")
                            connection_errors += 1
                    else:
                         print(f"WARNING: Line {line.id} missing point IDs")
                         connection_errors += 1
                except Exception as e:
                     print(f"Error connecting points for line {line.id}: {e}")
                     connection_errors += 1
            if connection_errors:
                print(f"WARNING: Total connection errors: {connection_errors}")

            # Восстанавливаем углы
            self.angles = []
            for angle_data in redo_state.get("angles", []):
                try:
                    # Используем метод from_dict объекта Angle
                    angle = Angle.from_dict(angle_data, line_id_map) # Передаем line_id_map
                    if angle:
                        angle.detal = self # Устанавливаем ссылку на деталь
                        self.angles.append(angle)
                        print(f"Restored angle {angle.id}")
                    else:
                       print(f"WARNING: Angle.from_dict returned None for data {angle_data.get('id', 'N/A')}")
                except Exception as e:
                    print(f"Error restoring angle {angle_data.get('id', 'N/A')}: {e}")

            # --- ИСПРАВЛЕНИЕ ВОССТАНОВЛЕНИЯ ВАЛЬЦОВОК ---
            # Восстанавливаем вальцовки с учетом новых ID линий
            self.valcs = []
            valc_restored = 0
            valc_skipped = 0
            for valc_data in redo_state.get("valcs", []):
                try:
                    # Используем метод from_dict объекта Valc, передавая line_id_map
                    valc = Valc.from_dict(self.page, valc_data, line_id_map) # Передаем line_id_map
                    if valc:
                        valc.detal = self # Устанавливаем ссылку на деталь
                        self.valcs.append(valc)
                        # Также добавляем ссылку в саму линию (на всякий случай)
                        if valc.line and valc not in valc.line.valcs:
                             valc.line.valcs.append(valc)
                        valc_restored += 1
                        print(f"Restored valc {valc.id} on line {valc.line.id if valc.line else 'None'}")
                    else:
                        valc_skipped += 1
                        print(f"WARNING: Could not restore valc from data: {valc_data}")
                except Exception as e:
                     print(f"Error restoring valc {valc_data.get('id', 'N/A')}: {e}")
                     valc_skipped += 1
            print(f"Valcs restored: {valc_restored}, skipped: {valc_skipped}")
            # --- КОНЕЦ ИСПРАВЛЕНИЯ ---

            # self.recalculate_angles() # Не пересчитываем углы, восстанавливаем их из истории
            self.draw_detal()
            print("Redo completed successfully")
        else:
            print("Nothing to redo - redo history is empty")
        print("=================\n")
    
    def is_edge_line(self, line: MyLine) -> tuple[bool, list[str]]:
        """Проверяет, является ли линия крайней и возвращает доступные позиции (start/end)"""
        # Для одиночной линии обе позиции доступны
        if len(self.lines) == 1:
            return True, ["start", "end"]
        
        # Проверяем первую точку линии (start)
        point1_connected = any(
            (l.x1 == line.x1 and l.y1 == line.y1) or 
            (l.x2 == line.x1 and l.y2 == line.y1)
            for l in self.lines if l != line
        )
        
        # Проверяем вторую точку линии (end)
        point2_connected = any(
            (l.x1 == line.x2 and l.y1 == line.y2) or 
            (l.x2 == line.x2 and l.y2 == line.y2)
            for l in self.lines if l != line
        )
        
        positions = []
        if not point1_connected:
            positions.append("start")
        if not point2_connected:
            positions.append("end")
        
        return len(positions) > 0, positions

    def add_valc(self, 
                line: MyLine, 
                valc_type: str = "paint", 
                valc_length: float = 10.0, 
                position: str = "start"):
        """Добавляет вальцовку к линии в указанной позиции"""
        is_edge, available_positions = self.is_edge_line(line)
        
        # Для некрайних линий не добавляем вальцовки
        if not is_edge:
            return
            
        # Проверяем, что позиция доступна для этой линии
        if position not in available_positions:
            return
        
        # Удаляем старую вальцовку на этой позиции, если есть
        self.valcs = [v for v in self.valcs if not (v.line == line and v.position == position)]
        
        valc = Valc(
            page=self.page,
            line=line,
            valc_type=valc_type,
            valc_length=valc_length,
            position=position
        )
        valc.detal = self # Устанавливаем ссылку на деталь
        self.valcs.append(valc)
        # Добавляем ссылку в саму линию
        if valc not in line.valcs:
            line.valcs.append(valc)
        self.draw_detal()
                
    def calculate_angle(self):
        """
        Вычисляет угол между двумя линиями и устанавливает параметры для отрисовки дуги.
        Теперь угол всегда вычисляется в наименьшей его части.
        """
        print(f"[ANGLE] Расчет угла между линиями {self.line1.id} и {self.line2.id}")
        # Получаем координаты точек
        x1, y1 = self.line1.x1, self.line1.y1
        x2, y2 = self.line1.x2, self.line1.y2
        x3, y3 = self.line2.x1, self.line2.y1
        x4, y4 = self.line2.x2, self.line2.y2

        # Определяем общую точку
        common_point = None
        if (x2, y2) == (x3, y3):
            common_point = (x2, y2)
            # Вектора: от точки к другим концам линий
            v1 = (x1, y1) # из (x2,y2) в (x1,y1)
            v2 = (x4, y4) # из (x3,y3) в (x4,y4)
        elif (x2, y2) == (x4, y4):
            common_point = (x2, y2)
            v1 = (x1, y1)
            v2 = (x3, y3)
        elif (x1, y1) == (x3, y3):
            common_point = (x1, y1)
            v1 = (x2, y2)
            v2 = (x4, y4)
        elif (x1, y1) == (x4, y4):
            common_point = (x1, y1)
            v1 = (x2, y2)
            v2 = (x3, y3)
        else:
            print("[ANGLE] Ошибка: Линии не соединены в общей точке.")
            return

        print(f"[ANGLE] Общая точка: {common_point}")
        # Преобразуем в векторы относительно общей точки
        v1 = (v1[0] - common_point[0], v1[1] - common_point[1])
        v2 = (v2[0] - common_point[0], v2[1] - common_point[1])

        print(f"[ANGLE] Вектор 1: {v1}")
        print(f"[ANGLE] Вектор 2: {v2}")

        # Вычисляем угол
        dot_product = v1[0] * v2[0] + v1[1] * v2[1]
        mag1 = math.sqrt(v1[0]**2 + v1[1]**2)
        mag2 = math.sqrt(v2[0]**2 + v2[1]**2)

        if mag1 == 0 or mag2 == 0:
            print("[ANGLE] Ошибка: Нулевая длина вектора.")
            return

        cos_angle = dot_product / (mag1 * mag2)
        # Ограничиваем значение cos_angle, чтобы избежать ошибок из-за плавающей запятой
        cos_angle = max(-1.0, min(1.0, cos_angle))

        angle_rad = math.acos(cos_angle)
        angle_deg = math.degrees(angle_rad)

        print(f"[ANGLE] Угол (acos между векторами): {angle_deg:.2f}°") # Это всегда меньший угол

        # Определяем направление дуги (против/по часовой стрелке)
        cross_product = v1[0] * v2[1] - v1[1] * v2[0]
        print(f"[ANGLE] Векторное произведение: {cross_product}")

        if cross_product > 0:
            # Угол "повернут" против часовой стрелки
            print("[ANGLE] Угол против часовой стрелки")
            sweep_direction = -1
        else:
            # Угол "повернут" по часовой стрелке
            print("[ANGLE] Угол по часовой стрелке")
            sweep_direction = 1

        # --- КЛЮЧЕВОЕ ИЗМЕНЕНИЕ: Всегда используем меньший угол ---
        self.external_angle_deg = angle_deg
        self.is_outer = self.external_angle_deg > 180 # Должно быть False

        print(f"[ANGLE] Окончательный external_angle_deg: {self.external_angle_deg:.2f}°")
        print(f"[ANGLE] is_outer: {self.is_outer}")

        # Вычисляем start_angle (угол начала дуги относительно оси X, от вектора v1)
        self.start_angle = math.atan2(v1[1], v1[0])
        print(f"[ANGLE] Start angle (рад): {self.start_angle:.4f}")

        # Вычисляем sweep_angle (угол поворота дуги, зависит от направления и внешнего угла)
        self.sweep_angle = sweep_direction * math.radians(self.external_angle_deg)
        print(f"[ANGLE] Sweep angle (рад): {self.sweep_angle:.4f}")

        print(f"[ANGLE] --- Конец расчета угла ---")
                    

    def recalculate_angles(self):
        print(f"[RU] recalculate_angles: НАЧАЛО выполнения. Всего точек: {len(self.points)}")

        self.angles = []  # Очищаем старые углы

        for point in self.points:
            connected_lines = point.connected_lines
            if len(connected_lines) < 2:
                continue

            print(f"[RU] Точка {point.id} имеет {len(connected_lines)} соединённых линий. Вычисляем углы.")

            for i in range(len(connected_lines)):
                for j in range(i + 1, len(connected_lines)):
                    line1 = connected_lines[i]
                    line2 = connected_lines[j]

                    if line1 is line2:
                        continue

                    print(f"[RU] Проверка угла между линией {line1.id} и {line2.id} в точке {point.id}")

                    # --- НАЧАЛО: Вычисление угла ---
                    common_point = (point.x, point.y)

                    # Вектор v1: от общей точки к другому концу line1
                    if (line1.x1, line1.y1) == common_point:
                        v1 = (line1.x2 - line1.x1, line1.y2 - line1.y1)
                    else:
                        v1 = (line1.x1 - line1.x2, line1.y1 - line1.y2)

                    # Вектор v2: от общей точки к другому концу line2
                    if (line2.x1, line2.y1) == common_point:
                        v2 = (line2.x2 - line2.x1, line2.y2 - line2.y1)
                    else:
                        v2 = (line2.x1 - line2.x2, line2.y1 - line2.y2)

                    print(f"  [RU] Вектор v1: {v1}")
                    print(f"  [RU] Вектор v2: {v2}")

                    # Вычисляем угол между векторами
                    dot_product = v1[0] * v2[0] + v1[1] * v2[1]
                    mag1 = math.sqrt(v1[0]**2 + v1[1]**2)
                    mag2 = math.sqrt(v2[0]**2 + v2[1]**2)

                    if mag1 == 0 or mag2 == 0:
                        print(f"  [RU] ОШИБКА: Одна из линий имеет нулевую длину.")
                        continue

                    cos_angle = dot_product / (mag1 * mag2)
                    cos_angle = max(-1.0, min(1.0, cos_angle))
                    angle_rad = math.acos(cos_angle)
                    angle_deg = math.degrees(angle_rad)

                    print(f"  [RU] Угол (acos): {angle_deg:.2f}°")  # Это всегда меньший угол

                    # --- ОПРЕДЕЛЕНИЕ НАПРАВЛЕНИЯ ДУГИ ---
                    # Мы хотим, чтобы дуга всегда рисовалась в сторону меньшего угла.
                    # Для этого используем векторное произведение.
                    cross_product = v1[0] * v2[1] - v1[1] * v2[0]

                    # Если cross_product > 0, то угол "повернут" против часовой стрелки.
                    # Если cross_product < 0, то угол "повернут" по часовой стрелке.
                    # Мы всегда хотим рисовать дугу в сторону меньшего угла, поэтому:
                    #   если cross_product > 0 -> sweep_direction = 1 (по часовой)
                    #   если cross_product < 0 -> sweep_direction = -1 (против часовой)
                    # Это гарантирует, что дуга будет рисоваться в сторону меньшего угла.
                    if cross_product > 0:
                        sweep_direction = 1   # По часовой стрелке
                    else:
                        sweep_direction = -1  # Против часовой стрелки

                    # --- ВЫБОР НАЧАЛЬНОГО ВЕКТОРА (start_angle) ---
                    # Теперь start_angle всегда будет рассчитываться от v1.
                    start_angle = math.atan2(v1[1], v1[0])

                    print(f"  [RU] sweep_direction: {sweep_direction}")
                    print(f"  [RU] start_angle: {start_angle:.4f}")

                    # --- СОЗДАНИЕ УГЛА ---
                    external_angle_deg = int(round(angle_deg))
                    sweep_angle = sweep_direction * math.radians(external_angle_deg)

                    angle = Angle(
                        intersection_x=common_point[0],
                        intersection_y=common_point[1],
                        start_angle=start_angle,
                        sweep_angle=sweep_angle,
                        external_angle_deg=external_angle_deg,
                        line1=line1,
                        line2=line2
                    )
                    angle.detal = self
                    self.angles.append(angle)

                    print(f"[RU] Угол между линией {line1.id} и {line2.id} успешно вычислен и добавлен.")

        print(f"[RU] recalculate_angles: ЗАВЕРШЕНО выполнение. Всего углов: {len(self.angles)}")
                                                                                                
    def are_connected(self, line1, line2):
        return (line1.x2 == line2.x1 and line1.y2 == line2.y1) or \
            (line1.x2 == line2.x2 and line1.y2 == line2.y2)
                                
    def create_point(self, x, y, radius, connect_to_point=None):
        point = Point(self.page, x, y, radius)
        point.detal = self  # Устанавливаем ссылку на деталь
        self.points.append(point)

        # Если указана точка для соединения И она допустима И не новая точка
        if connect_to_point and connect_to_point in self.points and connect_to_point != point:
            # Создаём линию между указанной точкой и новой точкой
            line = self.create_line(connect_to_point.x, connect_to_point.y, point.x, point.y)
            line.connect_points(connect_to_point, point)
            # self._check_and_disable_valc_for_point(connect_to_point) # Проверка, нужна ли тут
            # ВАЖНО: Не вызываем draw_detal или save_state здесь!
        elif len(self.points) > 1:
            # Если connect_to_point не указана ИЛИ недопустима, используем старое поведение:
            # соединяем с points[-2] (предыдущей добавленной точкой)
            prev_point = self.points[-2]
            line = self.create_line(prev_point.x, prev_point.y, point.x, point.y)
            line.connect_points(prev_point, point)
            # self._check_and_disable_valc_for_point(prev_point) # Проверка, нужна ли тут
            # ВАЖНО: Не вызываем draw_detal или save_state здесь!

        # self.compile_lines() # Обычно вызывается после добавления точки, но до отрисовки
        # self.draw_detal() # Убираем из create_point
        # self.save_state() # Убираем из create_point
        return point # Возвращаем созданную точку        
    def _check_and_disable_valc_for_point(self, point):
        """Проверяет, принадлежит ли точка к вальцовке и отключает ее при необходимости."""
        threshold = 0.1  # Допустимая погрешность при сравнении координат
        
        # Ищем все линии, связанные с этой точкой
        connected_lines = []
        for line in self.lines:
            if (line.point1 and line.point1.id == point.id) or (line.point2 and line.point2.id == point.id):
                connected_lines.append(line)
        
        # Для каждой связанной линии проверяем вальцовки
        for line in connected_lines:
            # Определяем позицию точки в линии (start или end)
            position = "start" if line.point1 and line.point1.id == point.id else "end"
            
            # Ищем вальцовку для этой линии и позиции
            for valc in self.valcs[:]:  # Используем копию списка для безопасного удаления
                if valc.line == line and valc.position == position:
                    # Удаляем вальцовку
                    self.valcs.remove(valc)
                    line.remove_connected_valc(valc)
                    print(f"Removed valc at {position} position for line {line.id}")
                    break
                                        
    def point_exists(self, x, y):
        res = None
        for point in self.points:
            if (x - point.x) ** 2 + (y - point.y) ** 2 <= point.radius ** 3:
                res = point
                break
        return res
    
    def point_exist_dragging(self):
        res = None
        for point in self.points:
            if point.is_dragging:
                res = point
                break
            
        return res

    def create_line(self, x1, y1, x2, y2):
        """Создает линию, проверяя существующие атрибуты."""
        # Проверяем, есть ли уже такая линия
        existing_line = next((l for l in self.lines 
                            if (l.x1 == x1 and l.y1 == y1 and l.x2 == x2 and l.y2 == y2)
                            or (l.x1 == x2 and l.y1 == y2 and l.x2 == x1 and l.y2 == y1)), None)
        
        if existing_line:
            print(f"Использована существующая линия (ID: {existing_line.id}, nominal_length={existing_line.nominal_length})")
            return existing_line
            
        line_name = f"line_{len(self.lines)+1}"
        line = MyLine(self.page, x1, y1, x2, y2, name=line_name)
        line.detal = self # Устанавливаем ссылку на деталь
        self.lines.append(line)
        print(f"Создана новая линия (ID: {line.id})")
        return line
        
    def compile_lines(self):
        """
        Обновляет координаты существующих линий, удаляет дубликаты,
        пересобирает self.lines из точек и пересчитывает углы.
        Учитывает и сохраняет связи линий с точками (connected_lines).
        """
        print(f"[RU] compile_lines: НАЧАЛО выполнения. Точек: {len(self.points)}, Линий до: {len(self.lines)}")

        # 1. Обновляем координаты существующих линий на основе точек
        for line in self.lines:
            if line.point1:
                line.x1 = line.point1.x
                line.y1 = line.point1.y
            if line.point2:
                line.x2 = line.point2.x
                line.y2 = line.point2.y

        # 2. Удаляем дубликаты линий (линии с одинаковыми парами точек)
        # Используем set для хранения frozenset'ов пар точек
        seen_pairs = set()
        unique_lines = []
        for line in self.lines:
            # Используем frozenset, чтобы порядок точек не имел значения (линия A-B == B-A)
            # Проверяем, что точка существует, прежде чем обращаться к её id
            if line.point1 and line.point2:
                point_pair = frozenset([line.point1.id, line.point2.id])
                if point_pair not in seen_pairs:
                    seen_pairs.add(point_pair)
                    unique_lines.append(line)
                else:
                    print(f"[RU]   Удалён дубликат линии между точками {line.point1.id} и {line.point2.id}")
                    # Удаляем линию из connected_lines у точек, если она была там
                    # Это важно, чтобы не осталось ссылок на удалённую линию
                    if line in line.point1.connected_lines:
                        line.point1.connected_lines.remove(line)
                    if line in line.point2.connected_lines:
                        line.point2.connected_lines.remove(line)
            else:
                # Линии без установленных точек оставляем как есть.
                # Или можно удалить, если они "висячие".
                unique_lines.append(line)
        self.lines = unique_lines
        print(f"[RU]   После удаления дубликатов: {len(self.lines)} линий")

        # 3. Теперь пересобираем связи точек с линиями (connected_lines)
        # Очищаем старые связи
        for point in self.points:
            point.connected_lines = []

        # Проходим по всем линиям и добавляем их обратно в connected_lines соответствующих точек
        # Это восстановит связи, потерянные при очистке выше, и учтёт обновлённые координаты
        for line in self.lines:
            # Проверяем, что линия соединена с точками из self.points
            # Если точка линии не в списке self.points, её связь не восстанавливаем
            if line.point1 and line.point1 in self.points:
                if line not in line.point1.connected_lines:
                    line.point1.connected_lines.append(line)
                    print(f"[RU]   -> Линия {line.id} добавлена в connected_lines точки {line.point1.id}")
            if line.point2 and line.point2 in self.points:
                if line not in line.point2.connected_lines:
                    line.point2.connected_lines.append(line)
                    print(f"[RU]   -> Линия {line.id} добавлена в connected_lines точки {line.point2.id}")

        # Также, если вдруг линия была создана и добавлена в self.lines вручную (например, в create_line),
        # но не попала в итоговый список self.lines из-за дубликатов, её связи с точками будут потеряны.
        # Но если она была в self.lines до compile_lines и не является дубликатом, она останется.

        # 4. Пересчитываем углы
        print(f"[RU]   Вызов recalculate_angles из compile_lines.")
        self.recalculate_angles()
        print(f"[RU] compile_lines: ЗАВЕРШЕНО выполнение. Линий: {len(self.lines)}, Углов: {len(self.angles)}")
                
    def add_angle(self, intersection_x, intersection_y, start_angle, sweep_angle, external_angle_deg, line1, line2):
        """Добавляет угол в список углов.
        ... (твой docstring)
        """
        print(f"[RU] add_angle: Создание объекта угла между линией {line1.id} и {line2.id}")
        angle = Angle(intersection_x,
                    intersection_y,
                    start_angle,
                    sweep_angle,
                    external_angle_deg,
                    line1, # Передаем первую линию
                    line2 # Передаем вторую линию
                    )
        angle.detal = self # Устанавливаем ссылку на деталь
        self.angles.append(angle)
        print(f"[RU]   -> Объект угла {angle.id} добавлен в self.angles. Всего углов теперь: {len(self.angles)}")        

    def shift_content(self, dx, dy):
        """
        Сдвигает все объекты детали на dx, dy.
        """
        # Сдвигаем точки
        for point in self.points:
            point.x += dx
            point.y += dy

        # Сдвигаем линии
        for line in self.lines:
            line.x1 += dx
            line.y1 += dy
            line.x2 += dx
            line.y2 += dy

        # Сдвигаем углы
        for angle in self.angles:
            # Сдвигаем точку пересечения
            angle.intersection_x += dx
            angle.intersection_y += dy
            # Если угла дуга или текст зависят от координат, их тоже нужно сдвинуть
            # (в текущей реализации Angle, дуга и текст пересчитываются при draw, так что этого достаточно)

        # Сдвигаем вальцовки
        for valc in self.valcs:
            # Вальцовка привязана к линии, но если у неё есть координаты, их тоже нужно сдвинуть
            # В текущей реализации Valc пересчитывает координаты при draw, так что тоже достаточно
            pass

        # Пересчитываем углы и длины, если нужно
        self.recalculate_angles()
        # self.compile_lines() # Только если это необходимо после сдвига

    def center_content(self):
        """
        Центрирует содержимое, сдвигая координаты объектов.
        """
        if not self.lines:
            # Если линий нет, центрируем по центру экрана
            target_x = self.page.width / 2 if self.page.width else 0
            target_y = (self.page.height - 200) / 2 if self.page.height else 0  # 200 - отступ сверху

            # Смещаем все объекты так, чтобы "центр" был в (target_x, target_y)
            # Но если нет линий, то нечего сдвигать. Крестик сам обновится.
            return

        # Находим границы схемы
        all_points = []
        for line in self.lines:
            all_points.extend([(line.x1, line.y1), (line.x2, line.y2)])

        if not all_points:
            return

        min_x = min(p[0] for p in all_points)
        min_y = min(p[1] for p in all_points)
        max_x = max(p[0] for p in all_points)
        max_y = max(p[1] for p in all_points)

        # Рассчитываем центр содержимого
        center_x = (min_x + max_x) / 2
        center_y = (min_y + max_y) / 2

        # Цель — чтобы центр содержимого совпадал с центром экрана
        target_x = self.page.width / 2
        target_y = (self.page.height - 200) / 2

        # Вычисляем смещение
        dx = target_x - center_x
        dy = target_y - center_y

        # Сдвигаем содержимое
        self.shift_content(dx, dy)

        # Обновляем отображение
        self.draw_detal()
                    

    def draw_detal(self):
        """Рисует деталь на канвасе."""
        # Проверяем, инициализирован ли канвас
        if not self.canvas or not hasattr(self.canvas, 'canvas'):
            print("Ошибка: Канвас не инициализирован")
            return

        print("Очистка холста через GridCanvas.clear_shapes...")
        self.canvas.clear_shapes() 
        print(f"Холст очищен, стрелка сохранена. Рисуем деталь: {len(self.points)} точек, {len(self.lines)} линий, {len(self.angles)} углов, {len(self.valcs)} вальцовок")
        # ----------------------------------------------------

        grid_canvas = self.canvas  
        if hasattr(grid_canvas, 'center_cross'):
            try:
                # Добавляем фигуры креста обратно на канвас
                self.canvas.canvas.shapes.extend(grid_canvas.center_cross.get_shapes())
                print("Крест добавлен обратно на канвас после очистки.")
            except Exception as e:
                print(f"Ошибка при добавлении креста обратно: {e}")
        # -----------------------------------------

        for line in self.lines:
            try:
                # Предполагается, что line.draw возвращает экземпляр ft.canvas.Line
                line_shape = line.draw(self.canvas.canvas)
                if line_shape:
                    self.canvas.canvas.shapes.append(line_shape)

                # *** КОД: ОТРИСОВКА ТЕКСТА ДЛИНЫ ЛИНИИ С УЧЕТОМ ЖЕЛАЕМОЙ СТОРОНЫ (БЕЗ АВТОКОРРЕКЦИИ) ***
                if line.nominal_length > 0:
                    # 1. Находим центр линии
                    center_x = (line.x1 + line.x2) / 2
                    center_y = (line.y1 + line.y2) / 2

                    # 2. Рассчитываем вектор направления линии (от точки 1 к точке 2)
                    line_dx = line.x2 - line.x1
                    line_dy = line.y2 - line.y1

                    # 3. Рассчитываем вектор, перпендикулярный линии, направленный "вверх" (сторона краски)
                    # Это вектор, повернутый на 90 градусов против часовой стрелки от line_direction
                    perp_dx_red = line_dy  # Вектор "вверх" (сторона краски)
                    perp_dy_red = -line_dx   # Вектор "вверх" (сторона краски)

                    # 4. Нормализуем вектор перпендикуляра для смещения
                    mag_perp = math.hypot(perp_dx_red, perp_dy_red)
                    if mag_perp > 0:
                        perp_dx_red /= mag_perp
                        perp_dy_red /= mag_perp

                    # 5. Устанавливаем базовое расстояние от линии до текста (в пикселях)
                    try:
                        from .styles import TEXT_LENGTH_BASE_OFFSET_PX
                        BASE_OFFSET = TEXT_LENGTH_BASE_OFFSET_PX
                    except ImportError:
                        BASE_OFFSET = 10  # Резервное значение

                    # --- НОВОЕ: Используем метод из MyLine для получения начального флага ---
                    # use_red_side теперь всегда определяется желаемой позицией
                    use_red_side = line.get_desired_text_side()
                    # --- КОНЕЦ НОВОГО ---

                    # --- УДАЛЕНО/ЗАКОММЕНТИРОВАНО: Проверка пересечения со всеми углами ---
                    # if use_red_side:  # Проверяем только если *желаемая* сторона - краска
                    #     for angle in self.angles:
                    #         # Проверяем, связан ли угол с этой линией
                    #         if angle.line1 == line or angle.line2 == line:
                    #             # Вычисляем приблизительную позицию текста угла
                    #             mid_angle = angle.start_angle + angle.sweep_angle / 2
                    #             text_angle_x = angle.intersection_x + math.cos(mid_angle) * 20
                    #             text_angle_y = angle.intersection_y + math.sin(mid_angle) * 20

                    #             # Проверяем пересечение с текстом длины линии
                    #             distance = math.hypot(center_x - text_angle_x, center_y - text_angle_y)
                    #             if distance < 30:  # Порог пересечения
                    #                 print(f"DEBUG: Пересечение текста длины линии {line.id} и угла {angle.id}. Меняем сторону.")
                    #                 use_red_side = False # Меняем на грунт
                    #                 break  # Выходим из цикла по углам, если нашли пересечение

                    # # Проверка пересечения со всеми вальцовками
                    # if use_red_side:  # Проверяем только если *еще* не нашли пересечение с углом
                    #     for valc in self.valcs:
                    #         if valc.line == line:
                    #             # Получаем координаты начала и конца вальцовки
                    #             start_x, start_y = valc.get_end_point_on_line()
                    #             # Вектор направления линии (единичный)
                    #             dir_dx, dir_dy = valc.get_direction_vector()
                    #             # Вектор перпендикулярный линии, направленный "вверх" (единичный)
                    #             perp_dx, perp_dy = valc.get_perpendicular_vector()
                    #             # Координаты середины вальцовки
                    #             mid_x = start_x + dir_dx * valc.valc_length / 2
                    #             mid_y = start_y + dir_dy * valc.valc_length / 2
                    #             # Координаты текста длины линии (с учётом желаемой стороны)
                    #             text_x = center_x + (perp_dx_red * BASE_OFFSET if line.get_desired_text_side() else -perp_dx_red * BASE_OFFSET)
                    #             text_y = center_y + (perp_dy_red * BASE_OFFSET if line.get_desired_text_side() else -perp_dy_red * BASE_OFFSET)
                    #             # Расстояние между текстом длины и серединой вальцовки
                    #             distance = math.hypot(text_x - mid_x, text_y - mid_y)
                    #             if distance < 20:  # Порог пересечения
                    #                 print(f"DEBUG: Пересечение текста длины линии {line.id} и вальцовки {valc.id}. Меняем сторону.")
                    #                 use_red_side = False # Меняем на грунт
                    #                 break  # Выходим из цикла по вальцовкам, если нашли пересечение
                    # --- КОНЕЦ УДАЛЕНОГО/ЗАКОММЕНТИРОВАННОГО ---

                    # 7. Определяем окончательное смещение (теперь всегда по желаемой стороне)
                    if use_red_side:
                        # Используем сторону краски (вверх)
                        offset_x = perp_dx_red * BASE_OFFSET
                        offset_y = perp_dy_red * BASE_OFFSET
                    else:
                        # Используем сторону грунта (вниз) — разворачиваем вектор
                        offset_x = -perp_dx_red * BASE_OFFSET
                        offset_y = -perp_dy_red * BASE_OFFSET

                    # 8. Рассчитываем позицию текста
                    text_x = center_x + offset_x
                    text_y = center_y + offset_y

                    # 9. Рассчитываем угол поворота текста
                    angle_deg_for_rotation = math.degrees(math.atan2(line_dy, line_dx))
                    # Ограничиваем угол для читаемости текста
                    if angle_deg_for_rotation > 90:
                        angle_deg_for_rotation -= 180
                    elif angle_deg_for_rotation < -90:
                        angle_deg_for_rotation += 180

                    # 10. Создаем объект текста
                    length_text = cv.Text(
                        x=text_x,
                        y=text_y,
                        text=f"{line.nominal_length:.0f} mm",
                        style=ft.TextStyle(
                            size=12,
                            color=ft.Colors.BLACK,
                            weight=ft.FontWeight.BOLD,
                        ),
                        alignment=ft.alignment.center,
                        rotate=math.radians(angle_deg_for_rotation),  # Поворот текста для удобства чтения
                    )

                    # 11. Добавляем текст на канвас
                    self.canvas.canvas.shapes.append(length_text)
                # *** КОНЕЦ КОДА: ОТРИСОВКА ТЕКСТА ДЛИНЫ ЛИНИИ С УЧЕТОМ ЖЕЛАЕМОЙ СТОРОНЫ (БЕЗ АВТОКОРРЕКЦИИ) ***

            except Exception as e:
                print(f"Ошибка при рисовании линии {getattr(line, 'id', 'N/A')}: {e}")

        # ... (код отрисовки углов, вальцовок, точек, обновления страницы)
        # Рисуем углы - предполагается, что Angle.draw добавляет свои элементы в canvas или возвращает их
        for angle in self.angles:
            try:
                # Angle.draw может добавлять элементы напрямую или возвращать их
                angle_result = angle.draw(self.canvas.canvas)
                # Если метод возвращает элемент(ы), добавляем их
                if angle_result:
                    if isinstance(angle_result, list):
                        for shape in angle_result:
                            self.canvas.canvas.shapes.append(shape)
                    else:
                        self.canvas.canvas.shapes.append(angle_result)
            except Exception as e:
                print(f"Ошибка при рисовании угла {getattr(angle, 'id', 'N/A')}: {e}")

        # Рисуем вальцовки - предполагается, что Valc.draw добавляет свои элементы в canvas или возвращает их
        for valc in self.valcs:
            try:
                # Valc.draw может добавлять элементы напрямую или возвращать их
                valc_result = valc.draw(self.canvas.canvas)
                # Если метод возвращает элемент(ы), добавляем их
                if valc_result:
                    if isinstance(valc_result, list):
                        for shape in valc_result:
                            self.canvas.canvas.shapes.append(shape)
                    else:
                        self.canvas.canvas.shapes.append(valc_result)
            except Exception as e:
                print(f"Ошибка при рисовании вальцовки {getattr(valc, 'id', 'N/A')}: {e}")

        # Рисуем точки поверх всего - создаем объекты ft.canvas.Circle и добавляем их
        for point in self.points:
            try:
                # Предполагается, что point.draw возвращает экземпляр ft.canvas.Circle
                point_shape = point.draw(self.canvas.canvas)
                if point_shape:
                    self.canvas.canvas.shapes.append(point_shape)
            except Exception as e:
                print(f"Ошибка при рисовании точки {getattr(point, 'id', 'N/A')}: {e}")

        # Обновляем страницу (это обновит и холст)
        try:
            self.page.update()
            print("Отрисовка детали завершена, страница обновлена.")
        except Exception as e:
            print(f"Ошибка при обновлении страницы: {e}")

    def get_uuid(self):
        """Возвращает UUID текущей детали."""
        return self.uuid
                
    def to_dict(self):
        """Возвращает деталь в виде словаря."""
        # Список точек
        points_info = [point.to_dict() for point in self.points]

        # Список линий (используем метод to_dict объекта MyLine)
        lines_info = [line.to_dict() for line in self.lines]

        # Список углов (используем метод to_dict объекта Angle)
        angles_info = [angle.to_dict() for angle in self.angles]

        # Список вальцовок (используем метод to_dict объекта Valc)
        valcs_info = [valc.to_dict() for valc in self.valcs]

        # Структура данных для сохранения
        detal_data = {
            "name": self.name,
            "uuid": self.uuid,
            "shtrips_length": self.shtrips_length,
            "shtrips_width": self.shtrips_width,
            "detal_width": self.detal_width,
            "thickness": self.thickness,
            "points": points_info,
            "lines": lines_info,
            "angles": angles_info,
            "valcs": valcs_info,
            "history": self.history,
            "redo_history": self.redo_history
        }

        return detal_data

    @classmethod
    def from_dict(cls, page, data):
        """Создает деталь из словаря."""
        print("=== DETAL DESERIALIZATION ===")
        
        # Создаем новый экземпляр детали
        # Предполагается, что canvas уже существует на странице или передается отдельно
        from views.app_container import AppContainer
        container = getattr(page, 'container', None)
        if container:
            canvas = container.canvas
        else:
            # fallback если контейнер не доступен
            canvas = None
            print("WARNING: Canvas not found in page.container")
            
        detal = cls(page, canvas)
        detal.name = data.get("name", "Загруженная деталь")
        detal.uuid = data.get("uuid", create_uuid())
        detal.shtrips_length = data.get("shtrips_length", 2000)
        detal.shtrips_width = data.get("shtrips_width", 312)
        detal.detal_width = data.get("detal_width", 312)
        detal.thickness = data.get("thickness", 0.45)
        detal.history = data.get("history", [])
        detal.redo_history = data.get("redo_history", [])
        print(f"Basic detal properties restored: {detal.name}")

        # Восстанавливаем точки
        detal.points = []
        point_id_map = {} # Словарь для связи старых и новых ID точек
        for point_data in data.get("points", []):
            try:
                point = Point.from_dict(page, point_data)
                if point:
                    point.detal = detal # Устанавливаем ссылку на деталь
                    detal.points.append(point)
                    point_id_map[point_data['id']] = point.id
                    print(f"Restored point {point.id} (original id: {point_data['id']})")
                else:
                   print(f"ERROR: Failed to restore point from {point_data}")
            except Exception as e:
                print(f"Error restoring point {point_data.get('id', 'N/A')}: {e}")

        # Восстанавливаем линии
        detal.lines = []
        line_id_map = {} # Словарь для связи старых и новых ID линий
        for line_data in data.get("lines", []):
            try:
                # Создаем копию данных линии с обновленными ID точек
                line_data_copy = line_data.copy()
                if 'point1_id' in line_data_copy and line_data_copy['point1_id']:
                    line_data_copy['point1_id'] = point_id_map.get(line_data_copy['point1_id'], line_data_copy['point1_id'])
                if 'point2_id' in line_data_copy and line_data_copy['point2_id']:
                    line_data_copy['point2_id'] = point_id_map.get(line_data_copy['point2_id'], line_data_copy['point2_id'])
                
                # Используем метод from_dict объекта MyLine
                line = MyLine.from_dict(page, line_data_copy)
                if line:
                    line.detal = detal # Устанавливаем ссылку на деталь
                    detal.lines.append(line)
                    line_id_map[line_data['id']] = line # Сохраняем объект линии
                    print(f"Restored line {line.id} (original id: {line_data['id']}) with points: {line.point1_id} - {line.point2_id}")
                else:
                   print(f"ERROR: Failed to restore line from {line_data}")
            except Exception as e:
                print(f"Error restoring line {line_data.get('id', 'N/A')}: {e}")

        # Восстанавливаем связи между точками и линиями
        connection_errors = 0
        for line in detal.lines:
            try:
                # --- ИСПРАВЛЕНИЕ: Проверяем и обновляем координаты линии после восстановления точек ---
                # После восстановления line.point1 и line.point2, координаты линии могут быть неактуальны
                # если они не были сохранены/восстановлены напрямую.
                # MyLine.from_dict устанавливает point1_id и point2_id, но не координаты x,y напрямую
                # если они не были в словаре data. connect_points должен это исправить.
                if line.point1_id and line.point2_id:
                    # Эти связи уже установлены в MyLine.from_dict через point1_id/point2_id?
                    # Нет, нужно явно найти точки и установить связи.
                    # Обновляем ссылки на точки
                    line.point1 = next((p for p in detal.points if p.id == line.point1_id), None)
                    line.point2 = next((p for p in detal.points if p.id == line.point2_id), None)
                    
                    if line.point1 and line.point2:
                        # connect_points установит point1_id/point2_id снова, но это не страшно
                        # и обновит координаты линии (x1,y1,x2,y2) на основе точек
                        line.connect_points(line.point1, line.point2) 
                        print(f"Connected line {line.id} to points {line.point1.id} and {line.point2.id}")
                        # --- ВАЖНО: Убедимся, что координаты линии обновлены ---
                        # connect_points должен это сделать, но явно проверим/установим
                        line.x1, line.y1 = line.point1.x, line.point1.y
                        line.x2, line.y2 = line.point2.x, line.point2.y
                        # ---
                    else:
                        print(f"WARNING: Could not find points for line {line.id}")
                        connection_errors += 1
                else:
                     print(f"WARNING: Line {line.id} missing point IDs")
                     connection_errors += 1
            except Exception as e:
                 print(f"Error connecting points for line {line.id}: {e}")
                 connection_errors += 1
                 
        if connection_errors:
            print(f"WARNING: Total connection errors: {connection_errors}")

        # Восстанавливаем углы
        detal.angles = []
        for angle_data in data.get("angles", []):
            try:
                # Используем метод from_dict объекта Angle
                angle = Angle.from_dict(angle_data, line_id_map) # Передаем line_id_map
                if angle:
                    angle.detal = detal # Устанавливаем ссылку на деталь
                    detal.angles.append(angle)
                    print(f"Restored angle {angle.id}")
                else:
                     print(f"WARNING: Angle.from_dict returned None for data {angle_data.get('id', 'N/A')}")
            except Exception as e:
                print(f"Error restoring angle {angle_data.get('id', 'N/A')}: {e}")

        # --- ИСПРАВЛЕНИЕ ВОССТАНОВЛЕНИЯ ВАЛЬЦОВОК ---
        # Восстанавливаем вальцовки с учетом новых ID линий
        detal.valcs = []
        valc_restored = 0
        valc_skipped = 0
        for valc_data in data.get("valcs", []):
            try:
                # Используем метод from_dict объекта Valc
                valc = Valc.from_dict(page, valc_data, line_id_map) # Передаем line_id_map
                if valc:
                    valc.detal = detal # Устанавливаем ссылку на деталь
                    detal.valcs.append(valc)
                    # Также добавляем ссылку в саму линию (на всякий случай)
                    # Проверка if valc not in valc.line.valcs может быть избыточной,
                    # если Valc.__init__ уже добавляет себя в line.valcs
                    if valc.line: # Убедимся, что линия существует
                       if valc not in valc.line.valcs:
                            valc.line.valcs.append(valc)
                       print(f"Restored valc {valc.id} on line {valc.line.id}")
                    else:
                         print(f"WARNING: Restored valc {valc.id} has no associated line")
                    valc_restored += 1
                    # print(f"Restored valc {valc.id} on line {valc.line.id if valc.line else 'None'}")
                else:
                    valc_skipped += 1
                    print(f"WARNING: Could not restore valc from  {valc_data}")
            except Exception as e:
                 print(f"Error restoring valc {valc_data.get('id', 'N/A')}: {e}")
                 valc_skipped += 1
                
        print(f"Valcs restored: {valc_restored}, skipped: {valc_skipped}")
        # --- КОНЕЦ ИСПРАВЛЕНИЯ ---
        print("=============================")
        return detal

    @staticmethod
    def load_detal_by_uuid(page, uuid_str):
        """Загружает деталь из базы данных по её UUID (из отдельного столбца)."""
        # Импортируем функцию выполнения запросов из search_panel
        # Помещаем импорт внутри метода, чтобы избежать проблем с циклическим импортом при старте модуля
        try:
            from views.search_panel import execute_query
        except ImportError as ie:
            print(f"Ошибка импорта execute_query: {ie}")
            show_snackbar(page, "Ошибка: Не удалось получить доступ к базе данных.", bgcolor=ft.Colors.RED_700)
            return None

        try:
            # --- ИЗМЕНЕНИЕ: Используем execute_query для поиска по отдельному столбцу uuid ---
            query_result = execute_query("SELECT data FROM detals WHERE uuid = ?", (uuid_str,))
            # ---
            if query_result:
                json_str = query_result[0][0] # Получаем JSON строку
                detal_dict = json.loads(json_str)
                # Загружаем деталь из словаря, передав page
                # Метод from_dict должен быть обновлён, чтобы принимать page
                loaded_detal = Detal.from_dict(page=page, data=detal_dict)
                if loaded_detal:
                    print(f"Деталь успешно загружена из UUID: {uuid_str}")
                    return loaded_detal
                else:
                    print(f"Не удалось создать объект детали из данных для UUID: {uuid_str}")
                    show_snackbar(page, "Ошибка при создании объекта детали.", bgcolor=ft.Colors.RED_700)
                    return None
            else:
                print(f"Деталь с UUID не найдена: {uuid_str}")
                show_snackbar(page, "Деталь не найдена.", bgcolor=ft.Colors.RED_700)
                return None
        except json.JSONDecodeError as error:
            error_msg = f"Ошибка при разборе JSON для UUID {uuid_str}: {error}"
            print(error_msg)
            show_snackbar(page, error_msg, bgcolor=ft.Colors.RED_700)
            return None
        except Exception as error: # Обработка других ошибок, включая возможные ошибки execute_query
            error_msg = f"Неожиданная ошибка при загрузке детали по UUID: {error}"
            print(error_msg)
            show_snackbar(page, error_msg, bgcolor=ft.Colors.RED_700)
            return None
                    
    def restore_objects_from_json(self, data):
        """Восстанавливает деталь из JSON-данных и применяет автосредование при необходимости."""
        logger.info("Начинаем восстановление объектов из JSON.")
        # Восстановление через from_dict()
        detal = self.from_dict(self.page, data)
        logger.info(f"Объект восстановлен с помощью from_dict(): {detal.uuid}")

        # Дополнительные операции после восстановления
        if self.page.narrow_screen:
            logger.info("Экран узкий; применяем авто-масштабирование и центровку.")
            detal.auto_scale_and_center()
        else:
            logger.info("Экран не узкий; пропускаем авто-масштабирование и центровку.")

        return detal

    def auto_scale_and_center(self):
        """Автоматически масштабирует и центрирует деталь при узком экране."""
        logger.info("Входим в функцию авто-масштабирования и центрирования.")
        # Получаем границы детали
        bounds = self.get_bounds()
        logger.info(f"Определены границы детали: {bounds}")

        # Получаем доступные размеры холста
        canvas_width, canvas_height = self.canvas.get_available_canvas_size()
        logger.info(f"Размеры холста: {canvas_width}x{canvas_height}")

        # Рассчитываем коэффициент масштабирования
        scaling_factor = self.calculate_scaling_factor(bounds, canvas_width, canvas_height)
        logger.info(f"Рассчитанный коэффициент масштабирования: {scaling_factor}")

        # Масштабируем детали
        self.apply_scaling(scaling_factor)
        logger.info("Применено масштабирование к элементам детали.")

        # Приводим к центру
        self.center_detail()
        logger.info("Деталь размещена в центре холста.")

        # Пересчитываем углы и валиковки после изменений
        self.recalculate_angles()
        logger.info("Пересчитаны углы после масштабирования и центрирования.")

        # Дополнительная мера предосторожности — перерисовка детали
        self.draw_detal()
        logger.info("Перерисована деталь после всех преобразований.")
    
    def get_bounds(self):
        """Получает границы детали по осям X и Y."""
        logger.info("Рассчитываем границы детали.")
        min_x = min(p.x for p in self.points)
        max_x = max(p.x for p in self.points)
        min_y = min(p.y for p in self.points)
        max_y = max(p.y for p in self.points)
        return {'min_x': min_x, 'max_x': max_x, 'min_y': min_y, 'max_y': max_y}

    def calculate_scaling_factor(self, bounds, canvas_width, canvas_height):
        """Рассчитывает коэффициент масштабирования для автоматического подбора детали под экран."""
        logger.info("Рассчитываем коэффициент масштабирования на основе границ детали и размеров холста.")
        detail_width = bounds['max_x'] - bounds['min_x']
        detail_height = bounds['max_y'] - bounds['min_y']
        
        scale_w = canvas_width / detail_width
        scale_h = canvas_height / detail_height
        
        # Добавляем множитель уменьшения (например, 0.8)
        additional_factor = 0.8  # Можешь подобрать свой комфортный коэффициент
        scaling_factor = min(scale_w, scale_h) * additional_factor
        
        logger.info(f"Конечный коэффициент масштабирования после поправок: {scaling_factor}")
        return scaling_factor
    
    def apply_scaling(self, factor):
        """Применяет масштабирование ко всем элементам детали."""
        logger.info(f"Применяем коэффициент масштабирования {factor} к элементам детали.")
        for point in self.points:
            logger.info(f"Масштабируем точку: До x={point.x}, y={point.y}")
            point.x *= factor
            point.y *= factor
            logger.info(f"Масштабировали точку: После x={point.x}, y={point.y}")
        
        for line in self.lines:
            logger.info(f"Масштабируем координаты линии с коэффициентом {factor}.")
            line.x1 *= factor
            line.y1 *= factor
            line.x2 *= factor
            line.y2 *= factor
        
        # Масштабируем углы и вальцовки аналогично, если нужно
        logger.info("Процесс масштабирования завершён.")

    def center_detail(self):
        """Приводит деталь к центру холста."""
        logger.info("Располагаем деталь в центре холста.")
        bounds = self.get_bounds()
        center_x = (bounds['min_x'] + bounds['max_x']) / 2
        center_y = (bounds['min_y'] + bounds['max_y']) / 2
        
        canvas_width, canvas_height = self.canvas.get_available_canvas_size()
        canvas_center_x = canvas_width / 2
        canvas_center_y = canvas_height / 2
        
        offset_x = canvas_center_x - center_x
        offset_y = canvas_center_y - center_y
        
        logger.info(f"Смещения для центрирования: x={offset_x}, y={offset_y}")
        
        for point in self.points:
            point.x += offset_x
            point.y += offset_y
        
        for line in self.lines:
            line.x1 += offset_x
            line.y1 += offset_y
            line.x2 += offset_x
            line.y2 += offset_y
        
        logger.info("Деталь успешно расположена в центре холста.")    

    def rotate_content(self, angle_degrees):
        """
        Поворачивает содержимое детали (точки, линии, углы) вокруг её центра.

        Args:
            angle_degrees (float): Угол поворота в градусах (положительный - по часовой стрелке).
        """
        if not self.points and not self.lines:
            print("Предупреждение: Нечего вращать, деталь пуста.")
            return # Нечего вращать

        angle_rad = math.radians(angle_degrees)

        # 1. Найти центр вращения (центр масс точек или центр ограничивающего прямоугольника)
        # Используем центр ограничивающего прямоугольника
        all_points = []
        for line in self.lines:
            all_points.extend([(line.x1, line.y1), (line.x2, line.y2)])
        for point in self.points:
            all_points.append((point.x, point.y))

        if not all_points:
            print("Предупреждение: Нет точек для вычисления центра вращения.")
            return

        min_x = min(p[0] for p in all_points)
        min_y = min(p[1] for p in all_points)
        max_x = max(p[0] for p in all_points)
        max_y = max(p[1] for p in all_points)

        center_x = (min_x + max_x) / 2
        center_y = (min_y + max_y) / 2

        print(f"Центр вращения: ({center_x}, {center_y}), Угол: {angle_degrees}°")

        # 2. Повернуть все точки
        for point in self.points:
            # Сдвинуть точку относительно центра
            rel_x = point.x - center_x
            rel_y = point.y - center_y
            # Применить матрицу поворота
            new_x = rel_x * math.cos(angle_rad) - rel_y * math.sin(angle_rad)
            new_y = rel_x * math.sin(angle_rad) + rel_y * math.cos(angle_rad)
            # Сдвинуть обратно
            point.x = new_x + center_x
            point.y = new_y

        # 3. Повернуть все линии (обновив их точки)
        for line in self.lines:
            # Повторяем для x1, y1
            rel_x = line.x1 - center_x
            rel_y = line.y1 - center_y
            new_x = rel_x * math.cos(angle_rad) - rel_y * math.sin(angle_rad)
            new_y = rel_x * math.sin(angle_rad) + rel_y * math.cos(angle_rad)
            line.x1 = new_x + center_x
            line.y1 = new_y + center_y

            # Повторяем для x2, y2
            rel_x = line.x2 - center_x
            rel_y = line.y2 - center_y
            new_x = rel_x * math.cos(angle_rad) - rel_y * math.sin(angle_rad)
            new_y = rel_x * math.sin(angle_rad) + rel_y * math.cos(angle_rad)
            line.x2 = new_x + center_x
            line.y2 = new_y + center_y

        # 4. Повернуть углы (обновив их точки пересечения и, возможно, дуги/тексты)
        # Углы зависят от координат точек пересечения линий, которые мы уже повернули.
        # Дуги и тексты пересчитываются при отрисовке, так что этого должно быть достаточно.
        # Но если у углов есть фиксированные координаты для дуги или текста, их тоже нужно повернуть.
        # Пока пропустим, проверим визуально. Если дуга/текст не следуют за углом - добавим.
        for angle in self.angles:
            # angle.intersection_x и angle.intersection_y - это центр угла, он уже повернулся как точка пересечения линий
            # Если у angle есть другие координаты (например, для дуги или текста), их нужно повернуть относительно нового центра.
            # Проверим, как рассчитываются координаты дуги и текста в `Angle.draw`. Там используется calculate_point_from_angle.
            # Это должно быть динамически, так что, возможно, поворот центра пересечения линий достаточно.
            # Однако, если угол хранит фиксированную длину дуги или смещение текста, это может повлиять.
            # Пока оставим так. Если визуально угол "разъедется", нужно будет доработать `Angle` или пересчитать его здесь.
            pass # Пока пропустим, посмотрим визуально

        # 5. Вальцовки привязаны к линиям и их положение (start/end) не зависит от координат точек линии напрямую.
        # Их позиция на линии (start/end) остается той же, но координаты концов линии изменились.
        # Метод `draw_detal` перерисует вальцовки, и они должны правильно отобразиться на новых концах линий.
        # Их не нужно сдвигать/поворачивать отдельно.
        for valc in self.valcs:
            # valc.line уже обновлена, так что при перерисовке она будет в новом месте
            pass # Пока пропустим, проверим визуально

        # 6. Пересчитать зависимости (углы, длины линий)
        self.recalculate_angles()
        self.compile_lines() # Пересчитывает self.lines_length и, возможно, другие параметры

        print(f"Содержимое детали повернуто на {angle_degrees}°.")