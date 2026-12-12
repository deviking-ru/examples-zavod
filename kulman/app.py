# app.py
import flet as ft
import re
import sqlite3
import os
from views.kulman import Kulman
from core.detal import Detal
from core.config import settings
from utils.views import show_snackbar

def initialize_database():
    """Инициализирует структуру базы данных, создает таблицы, если они не существуют."""
    db_path = settings.DB_PATH
    print(f"Проверка базы данных: {db_path}")
    db_exists = os.path.exists(db_path)
    print(f"База данных существует: {db_exists}")

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    # *** ИЗМЕНЕНИЕ: Добавляем столбец uuid в CREATE TABLE ***
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS detals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            data TEXT NOT NULL,
            uuid TEXT NOT NULL UNIQUE -- Добавляем столбец uuid
        )
    """)
    conn.commit()
    conn.close()
    print("Структура базы данных инициализирована (таблица detals с uuid).")

def main(page: ft.Page):
    page.title = "Чертёжник"
    page.theme_mode = ft.ThemeMode.DARK

    # *** НОВОЕ: Инициализация базы данных при старте приложения ***
    initialize_database()
    # ***

    # --- ИЗМЕНЕНИЕ: Проверяем page.route СРАЗУ при запуске main ---
    print(f"--- LAUNCH PARAMS при запуске main: {getattr(page, 'launch_params', 'Атрибут launch_params отсутствует')} ---")
    initial_route = page.route # Сохраняем исходный маршрут
    print(f"--- PAGE.ROUTE при запуске main (до page.go): '{initial_route}' ---")

    # Проверяем, был ли маршрут /detal/{uuid}
    detal_match_at_start = re.match(r'^/detal/([a-f0-9-]{36})$', initial_route)
    initial_uuid_to_load = None
    if detal_match_at_start:
        initial_uuid_to_load = detal_match_at_start.group(1)
        print(f"--- Найден UUID для загрузки при запуске: {initial_uuid_to_load} ---")
    else:
        print("--- При запуске не найден маршрут /detal/{uuid} ---")
    # ---

    def route_change(route):
        # *** ЛОГИРОВАНИЕ: Проверяем page.route и launch_params при каждом изменении маршрута ***
        print(f"--- ROUTE CHANGE CALLED ---")
        print(f"Page.route: '{page.route}'")
        print(f"Page.launch_params (в route_change): {getattr(page, 'launch_params', 'Атрибут launch_params отсутствует')}")
        # ***

        page.views.clear()
        print(f"Маршрут изменён на: {page.route}") # Отладка

        # --- Проверяем маршрут /detal/{uuid} ---
        detal_match = re.match(r'^/detal/([a-f0-9-]{36})$', page.route)
        if detal_match:
            detal_uuid = detal_match.group(1)
            print(f"Загрузка детали по UUID из маршрута: {detal_uuid}")

            # Пытаемся загрузить деталь по UUID напрямую из базы
            loaded_detal = Detal.load_detal_by_uuid(page, detal_uuid)
            if loaded_detal:
                # Если загрузка успешна, создаём Kulman, передаём ему загруженную деталь
                # и строим интерфейс с этой деталью
                # ВАЖНО: Не открываем панель поиска, так как загружена конкретная деталь
                kulman_instance = Kulman(page, initial_detal=loaded_detal) # ИЗМЕНЕНИЕ: передаём деталь
                page.views.append(
                    ft.View(
                        route=page.route, # Можно оставить оригинальный маршрут с UUID
                        controls=[kulman_instance.build()],
                        vertical_alignment=ft.MainAxisAlignment.CENTER,
                    )
                )
                print("Загружено представление детали (из /detal/{uuid}) добавлено в стек.")
                # page.update() вызывается в конце route_change
            else:
                # Если не удалось загрузить, возвращаем на главную или показываем ошибку
                print(f"Не удалось загрузить деталь с UUID: {detal_uuid}")
                # show_error_view(page, "Деталь не найдена или недоступна.")
                # Пока что вернёмся на главную, если загрузка не удалась
                page.go("/")
                return # Не вызываем page.update() здесь, так как page.go обновит
        # ---
        elif page.route == "/":
            # --- ИЗМЕНЕНИЕ: Передаём initial_uuid_to_load в Kulman ---
            # Просто запускаем обычный Kulman, но с возможностью загрузить деталь позже
            # или с деталью, загруженной по UUID при первом открытии страницы
            kulman_instance = Kulman(page, initial_uuid_to_load=initial_uuid_to_load) # Передаём UUID
            page.views.append(
                ft.View(
                    route="/",
                    controls=[kulman_instance.build()],
                    vertical_alignment=ft.MainAxisAlignment.CENTER,
                )
            )
            print("Запуск стандартного экземпляра Kulman с потенциальной отложенной загрузкой.")
            # --- ВАЖНО: Вызываем finalize_detal_load ПОСЛЕ добавления view и page.update ---
            page.update() # Обновляем страницу, чтобы canvas был добавлен
            # Теперь можно безопасно вызвать отрисовку, если была загруженная деталь
            kulman_instance.finalize_detal_load() # Вызываем метод для отрисовки
            # ---

            # *** ДОБАВЛЯЕМ ЭТОТ БЛОК ***
            # Открываем панель поиска только если НЕ была загружена конкретная деталь через initial_detal.
            # Это предотвращает открытие панели при переходе по прямой ссылке на деталь.
            # initial_uuid_to_load может быть установлен, но деталь может не загрузиться,
            # тогда мы всё равно хотим открыть панель поиска.
            # kulman_instance.page.detal.uuid может отличаться от initial_uuid_to_load,
            # если initial_uuid_to_load был использован и деталь загружена.
            # Лучший способ - проверить, была ли передана initial_detal в Kulman при создании,
            # но мы можем проверить, изменился ли UUID у текущей детали page.detal после инициализации Kulman
            # и finalize_detal_load.
            # Более простой способ: проверить, был ли initial_uuid_to_load и была ли деталь загружена.
            # Kulman устанавливает self._pending_detal_to_draw, если деталь была загружена по UUID.
            # Но finalize_detal_load сбрасывает _pending_detal_to_draw.
            # Проверим, существовал ли _pending_detal_to_draw до вызова finalize_detal_load.
            # В текущей реализации Kulman, _pending_detal_to_draw устанавливается в __init__.
            # Если _pending_detal_to_draw был установлен, значит, была попытка загрузки по UUID.
            # finalize_detal_load проверяет его и сбрасывает.
            # Проверим, был ли _pending_detal_to_draw до finalize_detal_load.
            # Т.к. finalize_detal_load вызывается сразу после page.update() в ветке elif page.route == "/",
            # и _pending_detal_to_draw устанавливался в __init__ Kulman, мы можем проверить его наличие
            # или его значение ДО finalize_detal_load и до вызова открытия панели.
            # НО, finalize_detal_load вызывается ПОСЛЕ page.update(), а open() панели может вызвать page.update().
            # Лучше проверить, была ли загружена деталь ПОСЛЕ finalize_detal_load.
            # Kulman в finalize_detal_load сбрасывает _pending_detal_to_draw.
            # Значит, если после finalize_detal_load атрибут _pending_detal_to_draw не существует или None,
            # это означает, что либо не было попытки загрузки, либо она была, но выполнена.
            # Но нам нужно отличить эти два случая.
            # Проверим, существовал ли _pending_detal_to_draw до finalize_detal_load и был ли он не None.
            # Для этого Kulman должен установить флаг, например, _was_initial_detal_loaded.
            # Но проще в app.py проверить, была ли деталь загружена к моменту этого кода,
            # сравнив текущий UUID детали с initial_uuid_to_load или проверив внутреннее состояние Kulman.
            # Kulman.__init__ устанавливает _pending_detal_to_draw.
            # finalize_detal_load сбрасывает его.
            # Если finalize_detal_load сработал, значит, была попытка загрузки и, возможно, успех.
            # Но если finalize_detal_load не нашёл деталь, _pending_detal_to_draw тоже сбросится.
            # Так что наличие _pending_detal_to_draw в __init__ и его отсутствие после finalize_detal_load
            # не гарантирует, что деталь *успешно* загружена.
            # Проверим, изменился ли UUID у page.detal после инициализации Kulman и finalize_detal_load.
            # Если initial_uuid_to_load был передан и page.detal.uuid == initial_uuid_to_load,
            # значит, деталь была успешно загружена.
            # Тогда НЕ открываем панель поиска.
            # Если initial_uuid_to_load был, но page.detal.uuid != initial_uuid_to_load,
            # значит, деталь не загрузилась, и можно открыть панель поиска.
            # Если initial_uuid_to_load не было, то точно открываем панель поиска.
            print("Проверка необходимости открытия панели поиска из app.route_change...")
            should_open_search_panel = True # По умолчанию открываем
            if initial_uuid_to_load:
                # Проверяем, совпадает ли UUID текущей детали с тем, который пытались загрузить
                current_detal_uuid = getattr(page.detal, 'uuid', None)
                if current_detal_uuid and current_detal_uuid == initial_uuid_to_load:
                    print(f"Деталь по UUID {initial_uuid_to_load} успешно загружена. Панель поиска НЕ открывается.")
                    should_open_search_panel = False
                else:
                    print(f"Деталь по UUID {initial_uuid_to_load} не была успешно загружена. Открываем панель поиска.")
                    # should_open_search_panel = True (уже по умолчанию)
            else:
                print("Не было попытки загрузки детали по UUID. Открываем панель поиска.")

            if should_open_search_panel:
                print("Попытка открыть панель поиска из app.route_change после создания Kulman и page.update()...")
                if hasattr(kulman_instance, 'container') and hasattr(kulman_instance.container, 'search_panel'):
                    # Обновляем размеры панели, если нужно, перед открытием
                    # kulman_instance.container.search_panel.update_size(page.width, page.height) # update_size может вызывать page.update()
                    # Вызываем open у панели
                    # К этому моменту page.overlay должен содержать панель, и page.update() уже был вызван.
                    # Это должно сработать.
                    kulman_instance.container.search_panel.open()
                    print("Панель поиска вызвана для открытия из app.route_change.")
                else:
                    print("ПРЕДУПРЕЖДЕНИЕ: search_panel не найдена в kulman_instance.container при попытке открытия из app.route_change.")
            else:
                print("Пропуск открытия панели поиска из app.route_change.")
            # *** КОНЕЦ БЛОКА ***

        else:
            # Обработка других маршрутов или 404
            print(f"Неизвестный маршрут: {page.route}")
            show_error_view(page, "Страница не найдена.")
            return # Не вызываем page.update() здесь, если show_error_view добавляет view

        # page.update() уже вызван выше, перед finalize_detal_load

    def show_error_view(page, message):
        """Отображает простое сообщение об ошибке."""
        page.views.clear()
        error_view = ft.View(
            route="/error",
            controls=[
                ft.Container(
                    content=ft.Text(message, size=20),
                    alignment=ft.alignment.center,
                )
            ],
            vertical_alignment=ft.MainAxisAlignment.CENTER,
        )
        page.views.append(error_view)
        page.update()

    def view_pop(view):
        if page.views:
            page.views.pop()
            if page.views:
                top_view = page.views[-1]
                page.go(top_view.route)

    page.on_route_change = route_change
    page.on_view_pop = view_pop

    # --- ИЗМЕНЕНИЕ: page.go("/") теперь вызывается здесь, чтобы инициировать route_change ---
    # Это заставит Flet вызвать route_change с "/", где мы создадим Kulman
    page.go("/") # Начинаем с главной страницы, но теперь у нас есть initial_uuid_to_load для Kulman


if __name__ == '__main__':
    ft.app(
        target=main,
        view=ft.WEB_BROWSER,
        port=8550, # Flet на 8550
        assets_dir='assets'
    )