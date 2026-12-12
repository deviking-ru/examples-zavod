# core/point.py

import flet as ft
import math
import logging

# --- ИМПОРТ СТИЛЕЙ ---
try:
    from .styles import size_usual_point, point_active_paint, point_inactive_paint, point_move_paint
except ImportError:
    print("Предупреждение: Стили для точек не найдены в core/styles.py. Используются значения по умолчанию.")
    size_usual_point = 5
    point_active_paint = ft.Paint(color=ft.Colors.YELLOW, style=ft.PaintingStyle.FILL)
    point_inactive_paint = ft.Paint(color=ft.Colors.BLACK, style=ft.PaintingStyle.FILL)
    point_move_paint = ft.Paint(color=ft.Colors.BLUE, style=ft.PaintingStyle.FILL)

class Point(ft.canvas.Circle):
    def __init__(self, page, x, y, radius=size_usual_point):
        # Инициализация родительского класса (flet.canvas.Circle) с начальным paint
        # Важно: paint может быть изменен toggle_state, но начальное значение задаётся здесь
        super().__init__(x=x, y=y, radius=radius, paint=point_inactive_paint)

        self.page = page
        self.x = x
        self.y = y
        self.radius = radius
        self.id = str(id(self))
        self.is_dragging = False
        self.connected_lines = []

        # --- ИЗМЕНЕНИЕ: Начальное состояние ---
        # Теперь __init__ устанавливает state='inactive', is_current=True
        # toggle_state() вызывается, чтобы paint стал соответствовать этим флагам.
        # Так как is_current=True и state='inactive', toggle_state установит paint=point_inactive_paint.
        # Это может быть не то, что нужно для новой точки.
        # В идеале, __init__ должен установить state='active', is_current=True (если точка сразу активна).
        # Но create_point -> reset_points затем установит state='active', is_current=True.
        # Поэтому, возможно, __init__ должен установить state='inactive', is_current=False.
        # Тогда create_point -> reset_points изменит на state='active', is_current=True и вызовет toggle_state.
        # Это логичнее.
        self.state = "inactive" # <-- Начальное состояние: inactive
        self.is_current = False # <-- Начальное состояние: не current (reset_points установит)
        # self.toggle_state() # <-- Убираем вызов toggle_state в __init__, чтобы не устанавливать paint до готовности
        # --- КОНЕЦ ИЗМЕНЕНИЯ ---

    # --- НОВОЕ СВОЙСТВО: совместимость с is_selected ---
    @property
    def is_selected(self):
        return self.is_current
    # --- КОНЕЦ НОВОГО СВОЙСТВА ---

    def changes(self, x, y):
        self.x = x
        self.y = y

    def dragging_on(self, gesture_detector):
        self.is_dragging = True
        # --- ИЗМЕНЕНИЕ: Устанавливаем state, затем обновляем paint ---
        self.state = "ready_to_move"
        self.toggle_state() # <-- Обновляет paint на основе state и is_current
        # --- КОНЕЦ ИЗМЕНЕНИЯ ---

    def dragging_off(self, gesture_detector):
        self.is_dragging = False
        # --- ИЗМЕНЕНИЕ: Устанавливаем state, затем обновляем paint ---
        self.state = "inactive"
        self.toggle_state() # <-- Обновляет paint на основе state и is_current
        # --- КОНЕЦ ИЗМЕНЕНИЯ ---

    def is_terminal(self):
        return len(self.connected_lines) <= 1

    # --- ОБНОВЛЁН: toggle_state (теперь УСТАНАВЛИВАЕТ paint, не ПЕРЕКЛЮЧАЕТ state) ---
    def toggle_state(self):
        """Обновляет paint точки в соответствии с её текущим state и is_current."""
        print(f"TOGGLE_STATE: Точка {self.id}, is_current={self.is_current}, state='{self.state}', is_terminal={self.is_terminal()}")
        # Устанавливаем paint на основе is_current и state, не изменяя state
        if not self.is_current:
            self.paint = point_inactive_paint
            print(f"  -> is_current=False, paint=INACTIVE")
        else: # is_current == True
            if self.state == "active":
                self.paint = point_active_paint
                print(f"  -> is_current=True, state='active', paint=ACTIVE")
            elif self.state == "ready_to_move":
                self.paint = point_move_paint
                print(f"  -> is_current=True, state='ready_to_move', paint=MOVE")
            elif self.state == "inactive": # Это может быть, если is_current стал True, но state ещё не обновлён
                # Если is_current=True, но state='inactive', возможно, это промежуточное состояние.
                # Решим, что paint в этом случае - active, если точка is_terminal, иначе move.
                # Или inactive. Лучше inactive, чтобы не было "активности" при state='inactive'.
                self.paint = point_inactive_paint
                print(f"  -> is_current=True, state='inactive', paint=INACTIVE (state не 'active' или 'ready_to_move')")
            else:
                # На всякий случай
                self.paint = point_inactive_paint
                print(f"  -> is_current=True, state неизвестный ('{self.state}'), paint=INACTIVE (дефолт)")
        print(f"  -> Конечное состояние: is_current={self.is_current}, state='{self.state}', paint=({self.paint.color})")

    # --- КОНЕЦ ОБНОВЛЁННОГО МЕТОДА ---

    def draw(self, canvas):
        return self

    def select(self):
        """Выделяет точку (делает текущей) и обновляет её состояние."""
        print(f"=== SELECT ТОЧКИ ({self.x}, {self.y}) ===")
        # 1. Сначала устанавливаем точку как текущую (и сбрасываем у других)
        self.set_current()
        # 2. Устанавливаем state в 'active' (или следующее логическое состояние, если нужно)
        #    Для простоты, делаем 'active', если точка is_terminal.
        #    Или 'ready_to_move', если is_terminal и была 'active'.
        #    Или 'ready_to_move', если не is_terminal и была 'inactive'.
        #    Это логика переключения, но теперь state устанавливается вручную перед вызовом toggle_state.
        #    select() обычно означает, что точка становится активной.
        #    Поэтому, установим state в 'active' или 'ready_to_move' в зависимости от is_terminal.
        #    Или просто 'active', а toggle_state сама решит, что делать с paint.
        #    Пусть toggle_state не переключает, а просто обновляет paint.
        #    Тогда select устанавливает is_current=True и, возможно, меняет state.
        #    Но обычно, если точка выделяется, она становится 'active'.
        #    Если is_terminal и была 'active', может быть 'ready_to_move'.
        #    Это логика переключения. Но toggle_state теперь не переключает state.
        #    Значит, select должен установить is_current=True и, возможно, изменить state вручную.
        #    Например, если точка is_terminal и была 'inactive', при select она становится 'active'.
        #    Или, если была 'active', при повторном select может стать 'ready_to_move'.
        #    Это требует логики переключения state внутри select, но toggle_state только обновляет paint.
        #    Это усложнит логику.
        #    ВАЖНО: toggle_state не должна вызывать переключение state.
        #    select: is_current=True, state='active' (или следующее), toggle_state (paint update).
        #    deselect: is_current=False, state='inactive', toggle_state (paint update).
        #    dragging_on: state='ready_to_move', toggle_state (paint update).
        #    dragging_off: state='inactive', toggle_state (paint update).
        #    __init__: is_current=False, state='inactive', toggle_state (paint update, если is_current станет True).
        #    reset_points: is_current=True/False, state='active'/'inactive', toggle_state (paint update).
        #    Это логично.
        #    Тогда, при select:
        #    - set_current() -> is_current=True для self, is_current=False для других.
        #    - Если is_terminal и self.state == 'inactive', self.state = 'active'.
        #    - Если is_terminal и self.state == 'active', self.state = 'ready_to_move'.
        #    - Если is_terminal и self.state == 'ready_to_move', self.state = 'inactive'.
        #    - Если не is_terminal и self.state == 'inactive', self.state = 'ready_to_move'.
        #    - Если не is_terminal и self.state == 'ready_to_move', self.state = 'inactive'.
        #    - toggle_state() -> paint update based on new state and is_current.
        #    Это возвращает переключение state в select.
        #    toggle_state остаётся "чистой" для paint.
        #    НО, ты сказал: "новая точка должна быть всегда active".
        #    Это означает, что *после* select* (или в её результате) точка *должна* быть active.
        #    Поэтому, если select *переключает* state, она может временно не быть active.
        #    Лучше, чтобы select *устанавливал* state в 'active' (если is_terminal) и вызывал toggle_state.
        #    А переключение между 'active', 'ready_to_move' - это отдельная логика, возможно, в другом методе.
        #    Например, double-click или что-то вроде toggle_selection_state().
        #    Пусть select просто делает точку текущей и активной (если is_terminal).
        #    Или, если is_current=True и is_terminal(), и state='active', то следующий select может вызвать переключение.
        #    Но toggle_state не переключает state.
        #    Тогда: select -> set_current (is_current=True), state='active' (или следующее), toggle_state (paint update).
        #    Логика переключения state должна быть в select, если она нужна.
        #    Для простоты: select -> set_current, state='active', toggle_state.
        #    Если is_terminal, и state='active', и снова select -> state='ready_to_move'.
        #    Но toggle_state не переключает state.
        #    Значит, select *должна* решать, какое state установить, исходя из текущего состояния и is_terminal.
        #    Это возвращает нас к переключению state внутри select.
        #    toggle_state = update_paint.
        #    select/deselect/dragging_on/off = set_state_and_is_current, call_toggle_state.
        #    Это правильно.

        # Текущая логика select: point.set_current(), point.toggle_state().
        # Мы хотим: point.set_current(), point.update_state_for_select(), point.toggle_state().
        # update_state_for_select решает, какое state установить.
        # toggle_state обновляет paint.

        # --- УСТАНАВЛИВАЕМ STATE ДЛЯ SELECT ---
        # Если точка is_terminal и была 'inactive', делаем 'active'.
        # Если точка is_terminal и была 'active', делаем 'ready_to_move'.
        # Если точка is_terminal и была 'ready_to_move', делаем 'inactive'.
        # Если точка не is_terminal и была 'inactive', делаем 'ready_to_move'.
        # Если точка не is_terminal и была 'ready_to_move', делаем 'inactive'.
        # Это переключение. Пусть будет так.
        # Сначала определим новое состояние.
        if self.is_terminal():
            if self.state == 'inactive':
                new_state = 'active'
            elif self.state == 'active':
                new_state = 'ready_to_move'
            elif self.state == 'ready_to_move':
                new_state = 'inactive'
            else:
                new_state = 'inactive' # fallback
        else: # not is_terminal
            if self.state == 'inactive':
                new_state = 'ready_to_move'
            elif self.state == 'ready_to_move':
                new_state = 'inactive'
            else:
                new_state = 'inactive' # fallback

        self.state = new_state
        # --- КОНЕЦ УСТАНОВКИ STATE ---

        # 3. Логируем результат
        self.log_state()
        print(f"Точка {self.id}: is_current = {self.is_current}, state = '{self.state}'")

        # 4. Обновляем paint
        self.toggle_state()


    def deselect(self):
        """Снимает выделение с точки (сбрасывает is_current)."""
        print(f"=== DESELECT ТОЧКИ ({self.x}, {self.y}) ===")
        if self.is_current:
            self.is_current = False
            # --- ИЗМЕНЕНИЕ: Устанавливаем state, затем обновляем paint ---
            self.state = "inactive" # <-- Сбрасываем state при deselect
            self.toggle_state() # <-- Обновляет paint на основе state и is_current
            # --- КОНЕЦ ИЗМЕНЕНИЯ ---
            self.log_state()
            print(f"Точка {self.id}: is_current = {self.is_current}, state = '{self.state}'")

    # --- ОБНОВЛЁН: set_current ---
    def set_current(self):
        """Делает эту точку текущей и сбрасывает is_current у других точек детали."""
        if not hasattr(self.page, 'detal') or not self.page.detal:
            return

        # Сбрасываем is_current у всех точек этой детали, кроме этой
        for other_point in self.page.detal.points:
            if other_point is not self and other_point.is_current:
                other_point.is_current = False
                # --- ИЗМЕНЕНИЕ: Устанавливаем state, затем обновляем paint ---
                other_point.state = "inactive" # <-- Устанавливаем state при сбросе is_current
                other_point.toggle_state()  # Обновляем paint
                # --- КОНЕЦ ИЗМЕНЕНИЯ ---
                other_point.log_state()
                print(f"Сброс is_current для точки {other_point.id}: is_current = {other_point.is_current}, state = '{other_point.state}'")

        # Устанавливаем is_current для этой точки
        self.is_current = True
        # state не изменяем здесь, пусть select сама решает, какое state установить

    # --- КОНЕЦ ОБНОВЛЁННОГО МЕТОДА ---

    # --- НОВЫЙ МЕТОД: is_point_near ---
    def is_point_near(self, x, y, threshold=15):
        """
        Проверяет, находится ли точка (x, y) близко к этой точке (self).
        threshold - максимальное расстояние (в пикселях).
        """
        distance = math.sqrt((self.x - x)**2 + (self.y - y)**2)
        return distance <= threshold
    # --- КОНЕЦ НОВОГО МЕТОДА ---

    def to_dict(self):
        """Возвращает точку в виде словаря."""
        return {
            "id": self.id,
            "x": self.x,
            "y": self.y,
            "radius": self.radius,
            "state": self.state,
            "is_current": self.is_current
        }

    @classmethod
    def from_dict(cls, page, data):
        """Создает точку из словаря."""
        point = cls(
            page=page,
            x=data["x"],
            y=data["y"],
            radius=data.get("radius", size_usual_point),
        )
        point.id = data["id"]
        point.state = data.get("state", "inactive")
        point.is_current = data.get("is_current", False)
        # point.toggle_state() # <-- Не вызываем toggle_state, так как state и is_current уже установлены из данных
        # Лучше вызвать toggle_state, чтобы paint обновился в соответствии с загруженным state и is_current
        point.toggle_state()
        return point

    def log_state(self):
        """Логирует состояние точки (is_current и state)."""
        print(f"  - Точка {self.id}: is_current = {self.is_current}, state = '{self.state}'")