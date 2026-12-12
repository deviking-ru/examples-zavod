# views/draw_area.py
import math
import flet as ft
import flet.canvas as cv
from flet.core.canvas.line import Line
from core.detal import Detal
from utils.views import show_snackbar
from core.styles import size_usual_point, point_active_paint, point_inactive_paint, point_move_paint
import logging 

# Получаем логгер для point, так как там будет выводиться состояние
point_logger = logging.getLogger('core.point')

class DrawArea:
    def __init__(self, page: ft.Page, grid_canvas, container):
        self.page = page
        self.grid_canvas = grid_canvas
        self.container = container
        self._init_gestures()

    def _init_gestures(self):
        self.gesture_detector = ft.GestureDetector(
            on_pan_start=self.on_pan_start,
            on_pan_update=self.on_pan_update,
            on_pan_end=self.on_pan_end,
            on_tap_down=self.canvas_click_event,
            expand=True
        )
        self.grid_canvas.add_gesture_detector(self.gesture_detector)

    def screen_to_canvas_coords(self, x, y):
        """Преобразует экранные координаты в координаты холста."""
        return x, y  # Так как смещения и масштабирования нет, просто возвращаем входные координаты

    def canvas_click_event(self, e):
        if not self.page.mode_editing:
            # Проверяем, есть ли загруженная деталь
            if hasattr(self.page, 'detal') and self.page.detal:
                # Если деталь есть, выводим её наименование
                detal_name = getattr(self.page.detal, 'name', 'Без имени') # Получаем имя, если есть
                show_snackbar(self.page, f"Чертёж: {detal_name}")
            else:
                # Если детали нет, выводим старое сообщение
                show_snackbar(self.page, "Включите режим редактирования")
            return # В обоих случаях выходим, если режим выключен

        # Преобразуем экранные координаты в координаты холста
        x, y = self.screen_to_canvas_coords(e.local_x, e.local_y)
        
        point = self.page.detal.point_exists(x, y)
        
        if point:
            self._handle_point_click(point, e)
        else:
            self._handle_canvas_click(e)
        
    def _handle_point_click(self, point, e):
        print(f"\n=== ОБРАБОТЧИК КЛИКА ПО ТОЧКЕ ===")
        print(f"Клик по точке: ({point.x}, {point.y})")
        print(f"Текущее состояние перетаскивания: {point.is_dragging}")
        
        # Сбрасываем выделение всех других точек
        for p in self.page.detal.points:
            if p != point and p.is_selected:
                print(f"Сброс выделения для точки ({p.x}, {p.y})")
                p.deselect() 
        
        if point.is_dragging:
            print("Отключение перетаскивания для этой точки")
            point.dragging_off(self.gesture_detector)
            if hasattr(self, 'dragging_point'):
                print(f"Удаление ссылки на перетаскиваемую точку (была: {id(self.dragging_point)})")
                del self.dragging_point
        else:
            point.select() # Вызываем существующий метод select, который выделяет и делает active
        
        self.page.detal.draw_detal()
                
    def _handle_canvas_click(self, e):
        # --- НОВОЕ: Проверяем, есть ли точка, которую нужно переместить по клику ---
        # (is_current=True и state='ready_to_move')
        moving_point_candidate = next((p for p in self.page.detal.points if p.is_current and p.state == 'ready_to_move'), None)
        if moving_point_candidate:
            self._move_point_by_click(e, moving_point_candidate) # Вызываем новый метод перемещения
            return # Выходим, если переместили по клику
        # --- КОНЕЦ НОВОГО ---

        # Если есть перетаскиваемая точка - перемещаем ее (существующая логика перетаскивания)
        if hasattr(self, 'dragging_point') and self.dragging_point:
            self._move_existing_point(e)
            return
        
        # Преобразуем экранные координаты в координаты холста
        # x, y = self.screen_to_canvas_coords(e.local_x, e.local_y)
        
        # Проверяем клик по линии
        line = next(
            (l for l in self.page.detal.lines 
            if self.is_point_near_line(e.local_x, e.local_y, l, threshold=15)),
            None
        )
        
        if line:
            self._handle_line_click(line, e)
        else:
            # Проверяем клик по углу с учетом масштаба и смещения
            angle = next(
                (a for a in self.page.detal.angles 
                if a.is_point_near(
                    e.local_x, e.local_y, 
                    threshold=25,
                    scale=1.0,  # Масштаб всегда равен единице
                    offset_x=0,  # Отсутствует смещение
                    offset_y=0
                )),
                None
            )
            
            if angle:
                self._handle_angle_click(angle, e)
            else:
                # Проверяем клик по точке (существующая логика, но изменяем вызов)
                clicked_point = next((p for p in self.page.detal.points if p.is_point_near(e.local_x, e.local_y, threshold=15)), None)
                if clicked_point:
                    clicked_point.select() # Вызываем существующий метод select
                    # self.page.detal.draw_detal() # Обычно toggle_state не вызывает draw_detal напрямую
                else:
                    # Проверяем клик по пустому месту - создаем новую точку (существующая логика)
                    self._create_new_point(e)
        
    def _move_existing_point(self, e):
        if hasattr(self, 'dragging_point') and self.dragging_point:
            # Преобразуем экранные координаты в координаты холста
            x, y = self.screen_to_canvas_coords(e.local_x, e.local_y)
            
            point = self.dragging_point
            point.changes(x, y)
            point.dragging_off(self.gesture_detector)
            del self.dragging_point  # Удаляем ссылку на точку
            self.page.detal.compile_lines()
            self.page.detal.recalculate_angles()
            self.page.detal.draw_detal()
            self.page.detal.save_state()

    # --- НОВЫЙ МЕТОД: Перемещение точки по клику ---
    def _move_point_by_click(self, e, moving_point):
        """
        Перемещает точку, которая is_current и в состоянии ready_to_move,
        на координаты e.local_x, e.local_y.
        После перемещения точка остаётся в состоянии ready_to_move.
        """
        print(f"Найдена точка {moving_point.id} для перемещения по клику.")
        # Преобразуем экранные координаты в координаты холста
        target_x, target_y = self.screen_to_canvas_coords(e.local_x, e.local_y)

        # Обновляем координаты точки
        print(f"Перемещение точки {moving_point.id} из ({moving_point.x}, {moving_point.y}) в ({target_x}, {target_y})")
        moving_point.changes(target_x, target_y)

        # ТОЧКА ОСТАЁТСЯ В СОСТОЯНИИ ready_to_move
        # moving_point.state = 'active'  # УБРАНО
        # moving_point.toggle_state()    # УБРАНО

        # Пересчитываем линии и углы
        self.page.detal.compile_lines()
        # Перерисовываем деталь
        self.page.detal.draw_detal()
        print(f"Точка {moving_point.id} перемещена. Пересчет и отрисовка завершены.")
    # --- КОНЕЦ НОВОГО МЕТОДА ---

    def _create_new_point(self, e):
        points_list = self.page.detal.points
        num_points = len(points_list)

        # Инициализируем переменную до условного блока
        target_point = None

        # Проверяем, есть ли точки вообще
        if num_points == 0:
            # Если точек нет, создаём первую точку (это логично)
            print("DEBUG: Создание первой точки.")
            pass # Или можно явно разрешить: print("Первая точка: разрешено создание.")
        else:
            # Находим точки, которые являются "активными" И "текущими" (is_current)
            # и при этом "крайними" по is_terminal()
            active_current_terminal_points = []
            for point in points_list:
                # Проверяем: state == "active" И is_current == True И is_terminal() == True
                if point.state == "active" and point.is_current and point.is_terminal():
                    active_current_terminal_points.append(point)
                    print(f"DEBUG: Найдена подходящая точка: ID {point.id}, State '{point.state}', is_current {point.is_current}, is_terminal() {point.is_terminal()}")

            # Проверяем, нашлась ли ровно одна подходящая точка
            if len(active_current_terminal_points) != 1:
                # Если нет подходящих точек или их больше одной - не создаём новую точку
                reason = "не найдена ровно одна активная, текущая и крайняя (по is_terminal) точка"
                if len(active_current_terminal_points) == 0:
                    reason = "нет точек, удовлетворяющих всем условиям: active, is_current, is_terminal"
                elif len(active_current_terminal_points) > 1:
                    reason = f"найдено {len(active_current_terminal_points)} подходящих точек"
                print(f"Создание точки невозможно: {reason}.")
                # show_snackbar(self.page, f"Создание невозможно: {reason}.", bgcolor=ft.Colors.YELLOW_700)
                # Или просто выходим
                return # Прерываем создание точки

            # Если нашлась ровно одна подходящая точка
            target_point = active_current_terminal_points[0]
            print(f"DEBUG: Целевая точка для соединения: ID {target_point.id}")

        # --- Код создания точки ---
        # Преобразуем экранные координаты в координаты холста
        x, y = self.screen_to_canvas_coords(e.local_x, e.local_y)
        # Передаём target_point (может быть None, если точек не было)
        new_point = self.page.detal.create_point(x, y, size_usual_point, connect_to_point=target_point)
        # Если new_point не None, reset_points установит ему is_current=True и state="active"
        if new_point: # Проверяем, была ли точка успешно создана
            print(f"DEBUG: Новая точка создана: ID {new_point.id}. Вызов reset_points.")
            self.reset_points(new_point) # Сбрасывает все is_current=False, state="inactive", устанавливает new_point.is_current=True, state="active"
            print(f"DEBUG: После reset_points: new_point.state='{new_point.state}', new_point.is_current={new_point.is_current}")
            print(f"DEBUG: new_point.is_terminal() = {new_point.is_terminal()}")
        self.page.detal.draw_detal()
        self.page.detal.save_state()
        # --- Конец кода ---
                                                    
    def _handle_line_click(self, line, e):
        print(f"\n>>> ПЕРЕД ОТКРЫТИЕМ ПАНЕЛИ СВОЙСТВ: line.nominal_length = {line.nominal_length}")
        panel = self.container.properties_panel
        panel.open("линии", line=line)
        
        if panel.is_open:
            try:
                new_length = float(panel.get_property_value())
                print(f">>> ПРИМЕНЕНИЕ НОВОЙ ДЛИНЫ: {new_length} (текущая: {line.nominal_length})")
                line.changes_nominal_length(new_length)
                print(f">>> ПОСЛЕ ПРИМЕНЕНИЯ: {line.nominal_length}")
                
                self.page.detal.save_state()
                self.page.detal.draw_detal()
            except ValueError:
                show_snackbar(self.page, "Некорректное значение")
            
    def _handle_angle_click(self, angle, e):
        panel = self.container.properties_panel
        panel.open("угол", angle=angle)
        
        if panel.is_open:
            try:
                new_angle = float(panel.get_property_value())
                angle.update_angle(new_angle)
                self.page.detal.recalculate_angles()
                self.page.detal.compile_lines()
                self.page.detal.save_state()
                if self.page.detal.debug_mode:
                    show_snackbar(self.page, "Угол обновлен")
            except ValueError:
                show_snackbar(self.page, "Некорректный угол")

    def is_point_near_line(self, x, y, line, threshold=10):
        # Преобразуем экранные координаты в координаты холста
        canvas_x, canvas_y = self.screen_to_canvas_coords(x, y)
        
        x1, y1, x2, y2 = line.x1, line.y1, line.x2, line.y2
        min_x = min(x1, x2) - threshold
        max_x = max(x1, x2) + threshold
        min_y = min(y1, y2) - threshold
        max_y = max(y1, y2) + threshold
        
        if not (min_x <= canvas_x <= max_x and min_y <= canvas_y <= max_y):
            return False
            
        return self.distance_point_to_line(canvas_x, canvas_y, line) <= threshold


    def reset_points(self, new_point):
        print("[RU] reset_points: НАЧАЛО выполнения")
        print(f"[RU]   new_point ID: {new_point.id}, is_current: {new_point.is_current}, state: '{new_point.state}'")

        for point in self.page.detal.points:
            print(f"[RU]   Проверка точки {point.id}: is_current = {point.is_current}, state = '{point.state}'")
            if point != new_point:
                if point.is_current:
                    print(f"[RU]   Сброс is_current для точки {point.id}: было is_current = {point.is_current}, state = '{point.state}'")
                    point.is_current = False
                    point.state = 'inactive'
                    point.toggle_state() # <-- Теперь обновит paint на inactive
                    print(f"[RU]   Стала is_current = {point.is_current}, state = '{point.state}'")
                else:
                    print(f"[RU]   Точка {point.id} уже не current (is_current = False), пропускаем toggle_state.")
            else:
                print(f"[RU]   Пропускаем new_point {new_point.id} в цикле")

        # Устанавливаем флаги для новой точки ПОСЛЕ сброса старых
        print(f"[RU]   Установка флагов для new_point {new_point.id}: is_current = True, state = 'active'")
        new_point.is_current = True
        new_point.state = 'active'
        # toggle_state вызывается для new_point, чтобы обновить её paint на active
        new_point.toggle_state() # <-- Теперь установит paint на active, не меняя state

        print("[RU] reset_points: Перед вызовом compile_lines и recalculate_angles")
        self.page.detal.compile_lines()
        self.page.detal.recalculate_angles()
        print("[RU] reset_points: После вызова compile_lines и recalculate_angles")

        # Перерисовываем деталь
        self.page.detal.draw_detal()
        print("[RU] reset_points: ЗАВЕРШЕНО выполнение")

        # Логирование состояния предыдущей точки
        previous_point = next((p for p in self.page.detal.points if p != new_point), None)
        if previous_point:
            print(f"[RU]   Состояние предыдущей точки: ID {previous_point.id}, is_current = {previous_point.is_current}, state = '{previous_point.state}'")
        print(f"[RU]   Состояние new_point: ID {new_point.id}, is_current = {new_point.is_current}, state = '{new_point.state}', is_terminal() = {new_point.is_terminal()}")
        
                    
    def distance_point_to_line(self, x, y, line):
        x1, y1, x2, y2 = line.x1, line.y1, line.x2, line.y2
        line_vec = (x2 - x1, y2 - y1)
        point_vec = (x - x1, y - y1)
        line_length_sq = line_vec[0]**2 + line_vec[1]**2
        
        if line_length_sq == 0:
            return math.hypot(x - x1, y - y1)
            
        t = max(0, min(1, (point_vec[0]*line_vec[0] + point_vec[1]*line_vec[1]) / line_length_sq))
        projection = (x1 + t*line_vec[0], y1 + t*line_vec[1])
        return math.hypot(x - projection[0], y - projection[1])

    def on_pan_start(self, e: ft.DragStartEvent):
        pass
    def on_pan_update(self, e: ft.DragUpdateEvent):
        pass                    
    def on_pan_end(self, e: ft.DragEndEvent):
        pass