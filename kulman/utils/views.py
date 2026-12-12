import flet as ft
import time
import threading

def show_snackbar(page: ft.Page, 
                  message: str, 
                  bgcolor=ft.Colors.GREEN_400, 
                  icon=ft.Icons.CHECK_CIRCLE, 
                  duration=2.0) -> None:
    """Показывает многострочное уведомление, которое выезжает по центру экрана."""
    def close_notification():
        # Проверяем, существует ли уведомление в списке controls
        if notification in page.overlay_stack.controls:
            # Анимация исчезновения
            notification.opacity = 0
            notification.offset = ft.Offset(0, -1)
            page.update()
            # Удаляем уведомление после анимации
            time.sleep(0.3)  # Ждем завершения анимации
            page.overlay_stack.controls.remove(notification)
            page.update()

    # Разделяем сообщение на строки
    message_lines = message.split("\n")  # Разделяем текст по символу новой строки

    # Создаем контейнер для уведомления
    notification = ft.Container(
        content=ft.Column(
            controls=[
                *[ft.Text(
                    line, 
                    size=16, 
                    color=ft.Colors.WHITE,
                    text_align=ft.TextAlign.CENTER,  # Выравниваем текст по центру
                ) for line in message_lines],  # Добавляем каждую строку как отдельный Text
            ],
            spacing=10,  # Расстояние между строками
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,  # Выравниваем колонку по центру
        ),
        bgcolor=bgcolor,
        padding=20,
        border_radius=10,
        opacity=0,
        offset=ft.Offset(0, -1),
        animate_opacity=300,
        animate_offset=300,
        # Центрируем по горизонтали
        left=page.width / 8, 
        right=page.width / 8,
        top=page.height / 2,  # Отступ сверху (можно настроить)
    )

    # Инициализируем overlay_stack, если его нет
    if not hasattr(page, "overlay_stack"):
        page.overlay_stack = ft.Stack(expand=True)
        page.overlay.append(page.overlay_stack)  # Добавляем как overlay

    # Добавляем уведомление в Stack
    page.overlay_stack.controls.append(notification)
    page.update()

    # Анимация появления
    notification.opacity = 0.8
    notification.offset = ft.Offset(0, 0)
    page.update()

    # Автоматическое закрытие через указанное время
    def auto_close():
        time.sleep(duration)
        close_notification()

    # Запускаем в фоновом потоке
    threading.Thread(target=auto_close, daemon=True).start()
    

def center_content(canvas_container, page):
    """
    Центрирует содержимое канваса с отступами 20px.
    """
    if not hasattr(page, "detal") or not page.detal.lines:
        return

    # Находим границы схемы
    all_points = []
    for line in page.detal.lines:
        all_points.extend([(line.x1, line.y1), (line.x2, line.y2)])
    
    if not all_points:
        return

    min_x = min(p[0] for p in all_points)
    min_y = min(p[1] for p in all_points)
    max_x = max(p[0] for p in all_points)
    max_y = max(p[1] for p in all_points)

    # Рассчитываем размеры схемы
    width = max_x - min_x
    height = max_y - min_y

    if width <= 0 or height <= 0:
        return

    # Рассчитываем масштаб для вписывания в доступную область
    available_width = page.width  # 40 + 20px с каждой стороны
    available_height = (page.height) - 200  # 500 Высота минус панель инструментов и отступы
    
    scale_x = available_width / width if width > available_width else 1.0
    scale_y = available_height / height if height > available_height else 1.0
    scale = min(scale_x, scale_y)  # Используем минимальный масштаб

    # Рассчитываем смещение для центрирования
    center_x = (min_x + max_x) / 2 
    center_y = (min_y + max_y) / 2 
    
    target_x = page.width / 2 
    target_y = available_height / 2 

    offset_x = target_x - center_x * scale
    offset_y = target_y - center_y * scale

    # Применяем трансформацию
    canvas_container.scale = scale
    canvas_container.left = offset_x
    canvas_container.top = offset_y
    
    # --- Обновление позиции центрального креста ---
    if hasattr(page, 'center_cross'):
        try:
            # Обновляем содержимое детали, чтобы убедиться, что все фигуры на месте
            page.detal.draw_detal()

            # Удаляем старые фигуры креста, если они были
            page.center_cross.remove_from_canvas(canvas_container.canvas)

            # Обновляем позицию креста
            page.center_cross.update_position(target_x, target_y)

            # Добавляем крест на канвас снова, чтобы он был поверх
            page.center_cross.add_to_canvas(canvas_container.canvas)

            print(f"Позиция креста обновлена и крест добавлен поверх: ({target_x}, {target_y})")
        except Exception as e:
            print(f"Ошибка при обновлении позиции креста: {e}")
    # ----------------------------------------------

    # Обязательно обновляем контейнер
    canvas_container.update()
    page.update()
