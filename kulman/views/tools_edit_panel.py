# views/tools_edit_panel.py
import flet as ft
from .left_opacity_panel import LeftOpacityPanel
from utils.views import show_snackbar


class ToolsEditPanel(LeftOpacityPanel):
    def __init__(self, page, on_close, width=300, height=100, bgcolor_opacity=0.5, bgcolor=ft.Colors.BLUE_GREY_900):
        super().__init__(
            on_close=on_close,
            width=width,
            height=height,
            bgcolor_opacity=bgcolor_opacity,
            bgcolor=bgcolor
        )
        self.page = page  # Сохраняем page как атрибут

        # Позиционируем панель внизу экрана
        self.bottom = 0
        self.left = 0
        self.right = 0
        self.offset = ft.Offset(0, 1)
        self.animate_offset = ft.Animation(600, "easeOut")

        # Создаем горизонтальный список иконок
        self.icon_buttons = ft.Row(
            controls=[
                ft.IconButton(
                    icon=ft.Icons.PASTE,
                    tooltip="Чертеж",
                    on_click=self.open_detal_properties,
                ),
                # ft.IconButton(
                #     icon=ft.Icons.UNDO,
                #     tooltip="Отменить",
                #     on_click=self.undo
                # ),
                # ft.IconButton(
                #     icon=ft.Icons.REDO,
                #     tooltip="Повторить",
                #     on_click=lambda e: self.page.detal.redo()
                # ),
                # --- Новые кнопки поворота ---
                ft.IconButton(
                    icon=ft.Icons.CENTER_FOCUS_STRONG,
                    tooltip="Центрировать",
                    on_click=self.center_content
                ),
                ft.IconButton(
                    icon=ft.Icons.ROTATE_RIGHT,
                    tooltip="Повернуть вправо (по часовой)",
                    on_click=self.rotate_content_right
                ),
                ft.IconButton(
                    icon=ft.Icons.ROTATE_LEFT,
                    tooltip="Повернуть влево (против часовой)",
                    on_click=self.rotate_content_left
                ),
                # --- Кнопка удаления точки ---
                ft.IconButton(
                    icon=ft.Icons.REMOVE,
                    tooltip="Удалить активную точку",
                    on_click=self.delete_active_point
                ),
                ft.IconButton(
                    icon=ft.Icons.DELETE,
                    tooltip="Очистить рабочее поле",
                    on_click=self.confirm_clear_canvas
                ),  # Обработчик для кнопки DELETE
                # --- Конец новых кнопок ---
            ],
            scroll=ft.ScrollMode.AUTO,
            spacing=10,
            alignment=ft.MainAxisAlignment.START,
        )

        # Основной контейнер панели
        self.content = ft.Container(
            content=self.icon_buttons,
            padding=10,
            alignment=ft.alignment.center,
        )

    def open_detal_properties(self, e):
        """
        Открывает панель свойств детали (PropertiesDetalPanel).
        """
        # Проверяем, что панель свойств существует
        if hasattr(self.page, 'container') and hasattr(self.page.container, 'properties_detal_panel'):
            properties_panel = self.page.container.properties_detal_panel
            # Используем метод open из LeftOpacityPanel (родительского класса)
            properties_panel.open()  # Убрано параметр label, так как у нас метод open() в PropertiesDetalPanel не требует параметров
        else:
            print("Ошибка: Не удалось найти PropertiesDetalPanel")

    def center_content(self, e):
        """Центрирует содержимое канваса"""
        if hasattr(self.page, "container") and hasattr(self.page.container, "canvas"):
            self.page.container.canvas.center_content()

    def undo(self, e):
        """Обработчик нажатия на кнопку Undo."""
        if hasattr(self.page, "detal"):
            self.page.detal.undo()
            self.page.detal.draw_detal()
            # --- ИСПРАВЛЕНИЕ: Вызов draw_arrow_indicator после отмены ---
            if hasattr(self.page, "container") and hasattr(self.page.container, "canvas"):
                self.page.container.canvas.draw_arrow_indicator()
            # ---
            self.page.update()

    def confirm_clear_canvas(self, e):
        """Открывает диалоговое окно для подтверждения очистки канваса."""
        def close_dialog(e):
            confirm_dialog.open = False
            self.page.update()  # Обновляем страницу после закрытия диалога

        def clear_canvas(e):
            if hasattr(self.page, "detal"):
                self.page.detal.clear_canvas()  # Вызываем метод очистки канваса
                show_snackbar(self.page, "Рабочая область очищена", bgcolor=ft.Colors.YELLOW_900)
            close_dialog(e)

        # Создаем диалоговое окно
        confirm_dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text("Подтверждение"),
            content=ft.Text("Вы уверены, что хотите очистить канвас? Это действие нельзя отменить."),
            actions=[
                ft.TextButton("Очистить", on_click=clear_canvas),
                ft.TextButton("Отмена", on_click=close_dialog),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )

        # Добавляем диалоговое окно в список наложенных объектов на странице
        self.page.overlay.append(confirm_dialog)
        # Открываем диалоговое окно
        confirm_dialog.open = True  # Открываем диалог
        self.page.update()  # Обновляем страницу

    # --- Новые методы поворота ---
    def rotate_content_left(self, e):
        """Поворачивает содержимое детали на -5 градусов."""
        if hasattr(self.page, "detal") and self.page.detal:
            print(f"Поворот детали на -5 градусов.")
            self.page.detal.rotate_content(-5)  # Вызов метода rotate_content с углом -5
            self.page.detal.center_content()
            self.page.detal.draw_detal()  # Перерисовка детали
            # --- ИСПРАВЛЕНИЕ: Вызов draw_arrow_indicator после поворота ---
            if hasattr(self.page, "container") and hasattr(self.page.container, "canvas"):
                self.page.container.canvas.draw_arrow_indicator()
            # ---
            self.page.update()  # Обновление страницы для отображения изменений
        else:
            print("Ошибка: Объект детали не найден на странице.")

    def rotate_content_right(self, e):
        """Поворачивает содержимое детали на +5 градусов."""
        if hasattr(self.page, "detal") and self.page.detal:
            print(f"Поворот детали на +5 градусов.")
            self.page.detal.rotate_content(5)  # Вызов метода rotate_content с углом +5
            self.page.detal.center_content()
            self.page.detal.draw_detal()  # Перерисовка детали
            # --- ИСПРАВЛЕНИЕ: Вызов draw_arrow_indicator после поворота ---
            if hasattr(self.page, "container") and hasattr(self.page.container, "canvas"):
                self.page.container.canvas.draw_arrow_indicator()
            # ---
            self.page.update()  # Обновление страницы для отображения изменений
        else:
            print("Ошибка: Объект детали не найден на странице.")
    # --- Конец новых методов ---

    def delete_active_point(self, e):
        """
        Удаляет точку, которая в данный момент имеет статус 'active'.
        """
        if not hasattr(self.page, "detal") or not self.page.detal:
            print("Ошибка: Объект детали не найден на странице.")
            show_snackbar(self.page, "Объект детали не найден", bgcolor=ft.Colors.RED_700)
            return

        active_point = None
        for point in self.page.detal.points:
            if point.state == "active":
                active_point = point
                break

        if not active_point:
            print("Информация: Активных точек для удаления не найдено.")
            show_snackbar(self.page, "Нет активной точки для удаления", bgcolor=ft.Colors.YELLOW_700)
            return

        # Проверка: если точка соединена с линиями, нужно принять решение
        # Вариант 1: Удалить точку и все связанные с ней линии (реализовано)
        # Вариант 2: Запретить удаление точки, если она соединена с линиями
        # Выбираем Вариант 1: удаляем точку и её линии.
        connected_lines = active_point.connected_lines.copy()  # Копируем список, чтобы безопасно итерировать

        # Удаляем точку из списка точек детали
        self.page.detal.points.remove(active_point)
        print(f"Точка {active_point.id} удалена из списка точек.")

        # Удаляем все линии, связанные с этой точкой
        for line in connected_lines:
            if line in self.page.detal.lines:
                self.page.detal.lines.remove(line)
                print(f"Линия {line.id} удалена из списка линий.")
                # Удаляем ссылки на эту линию из других точек, если они есть
                for p in self.page.detal.points:
                    if line in p.connected_lines:
                        p.connected_lines.remove(line)

        # Пересчитываем углы, так как структура изменилась
        self.page.detal.recalculate_angles()

        # Перерисовываем деталь
        self.page.detal.draw_detal()

        # Вызываем обновление индикатора стрелки, если он есть
        if hasattr(self.page, "container") and hasattr(self.page.container, "canvas"):
            self.page.container.canvas.draw_arrow_indicator()

        # Обновляем страницу
        self.page.update()

        print(f"Активная точка {active_point.id} и связанные с ней линии успешно удалены.")
        show_snackbar(self.page, f"Активная точка и её линии удалены", bgcolor=ft.Colors.GREEN_700)
