# views/load_detal_dialog.py
import flet as ft
import sqlite3
import os
import json
from core.config import settings # Используем путь из настроек
from core.detal import Detal
from utils.views import show_snackbar
from utils.views import center_content as utils_center_content  # Импортируем центрирование

DB_PATH = settings.DB_PATH # Используем путь из настроек

class LoadDetalDialog:
    def __init__(self):
        self.page = None  # Будет установлено при вызове open
        self.selected_callback = None # Callback для передачи результата
        self._init_ui()

    def _init_ui(self):
        """Инициализация пользовательского интерфейса диалога"""
        # Заголовок
        self.header = ft.Container(
            content=ft.Text("Загрузить деталь", size=20, weight=ft.FontWeight.BOLD),
            alignment=ft.alignment.center,
            padding=10,
        )

        # Основная область с прокруткой для списка деталей
        self.list_area = ft.ListView(
            expand=True,
            padding=ft.padding.all(10),
        )

        # Подвал с кнопкой "Закрыть"
        # on_click будет установлено в open()
        self.close_button = ft.ElevatedButton(
            text="Закрыть",
            # on_click=self._on_close_dialog, # <-- НЕ УСТАНАВЛИВАЕМ напрямую
        )

        self.footer = ft.Container(
            content=self.close_button,
            alignment=ft.alignment.center,
            padding=10,
        )

        # Основной контейнер диалога
        self.content = ft.Column(
            controls=[
                self.header,
                ft.Divider(),
                self.list_area,
                ft.Divider(),
                self.footer,
            ],
            expand=True,
            spacing=0
        )

        # Установим фиксированный размер для диалога
        self.width = 400
        self.height = 500

        # --- ОСНОВНОЙ КОНТЕЙНЕР ДИАЛОГА ---
        # Теперь dialog_container будет Stack, который центрирует Card и фон
        self.dialog_container = ft.Stack(
            controls=[
                # Фоновый прозрачный контейнер
                ft.Container(
                    bgcolor=ft.Colors.BLACK,
                    opacity=0.5,  # Затемнение фона: 50% прозрачности
                    expand=True,  # Занимает всё пространство Stack
                ),
                # Контейнер с Card (диалогом), который будет отцентрирован
                ft.Container(
                    content=ft.Card(
                        content=ft.Container(
                            content=self.content,
                            padding=10,
                        ),
                        # *** НАСТРОЙКА ПРОЗРАЧНОСТИ ДИАЛОГА ***
                        # Убираем стандартный фон Card (он белый)
                        # Устанавливаем прозрачный фон для Card
                        # bgcolor=ft.Colors.TRANSPARENT, # <-- Не работает в Card
                        # Вместо этого, устанавливаем Card с opacity
                        # Card сам не имеет опции opacity, но его Container-родитель может
                    ),
                    width=self.width,
                    height=self.height,
                    alignment=ft.alignment.center,
                    # *** УСТАНАВЛИВАЕМ ПРОЗРАЧНОСТЬ НА КОНТЕЙНЕРЕ С CARD ***
                    opacity=0.7, # <-- Прозрачность самого диалога: 70% непрозрачности = 30% прозрачности
                )
            ],
            alignment=ft.alignment.center,
            expand=True, # Stack растягивается на весь overlay
        )
        # ---

    def open(self, page, selected_callback):
        """Открывает диалог загрузки детали."""
        print("Открытие диалога загрузки детали...")
        if not page:
            print("Ошибка: page равен None в LoadDetalDialog.open")
            return
        # page передается как аргумент
        self.page = page
        self.selected_callback = selected_callback

        # - ИСПРАВЛЕНИЕ ПЕРЕДАЧИ PAGE -
        # Устанавливаем обработчик закрытия с лямбдой, фиксирующей page
        # Это решает проблему AttributeError: 'ControlEvent' object has no attribute 'overlay'
        self.close_button.on_click = lambda e: self._on_close_dialog(page)
        # -

        # Проверяем, есть ли уже диалог на странице
        # Теперь проверяем по экземпляру Stack
        existing_dialogs = [c for c in self.page.overlay if isinstance(c, ft.Stack) and c == self.dialog_container]
        if existing_dialogs:
            # Удаляем существующий диалог перед открытием нового
            self.page.overlay.remove(existing_dialogs[0])
            self.page.update()

        # Добавляем диалог в overlay
        self.page.overlay.append(self.dialog_container)
        self.page.update()

        # Загружаем список деталей
        self._load_detal_list(page)

    def _on_close_dialog(self, page):
        """Закрывает диалог загрузки детали."""
        print("Закрытие диалога загрузки детали...")
        if self.dialog_container in page.overlay:
            page.overlay.remove(self.dialog_container)
            page.update()

    def _load_detal_list(self, page):
        """Загружает список деталей из базы данных и отображает их."""
        print("Начало загрузки списка деталей для диалога...")
        if not hasattr(self, 'list_area') or not self.list_area:
            print("Ошибка: self.list_area не инициализирован или равен None")
            return

        self.list_area.controls.clear()

        if not os.path.exists(DB_PATH):
            print(f"База данных не найдена: {DB_PATH}")
            self.list_area.controls.append(ft.Text("База данных не найдена."))
            self.list_area.update()
            return

        conn = None
        try:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            cursor.execute("SELECT id, name FROM detals ORDER BY name")
            detals = cursor.fetchall()
            conn.close()
            print(f"Получен список деталей: {detals}")

            # Создаем список ListTile для деталей
            detal_list_tiles = []
            for detal_id, detal_name in detals:
                # Передаем page и detal_id в lambda
                delete_button = ft.IconButton(
                    icon=ft.Icons.DELETE_FOREVER,
                    tooltip="Удалить деталь",
                    on_click=lambda e, p=page, id=detal_id: self._confirm_delete_detail(p, id) # Передаем page
                )
                list_tile = ft.ListTile(
                    title=ft.Text(detal_name),
                    leading=ft.Icon(ft.Icons.DESCRIPTION),
                    trailing=delete_button, # Добавляем кнопку удаления
                    on_click=self._on_detal_selected,
                    data={"id": detal_id, "name": detal_name}, # Сохраняем данные в data
                )

                # Обернем ListTile в контейнер для добавления стилей
                tile_container = ft.Container(
                    content=list_tile,
                    padding=ft.padding.symmetric(vertical=2),
                    border=ft.border.all(0.5, ft.Colors.GREY_300), # Тонкая рамка
                    border_radius=5,
                    data={"id": detal_id, "name": detal_name} # Дублируем data в контейнер
                )
                detal_list_tiles.append(tile_container)

            # Добавляем список в область
            for container in detal_list_tiles:
                self.list_area.controls.append(container)
            self.list_area.update()
            print("Список деталей загружен в диалог")

        except sqlite3.Error as e:
            print(f"Ошибка базы данных при загрузке списка деталей: {e}")
            self.list_area.controls.append(ft.Text("Ошибка загрузки списка деталей."))
            self.list_area.update()
        except Exception as e:
            print(f"Неизвестная ошибка при загрузке списка деталей: {e}")
            self.list_area.controls.append(ft.Text("Ошибка загрузки списка деталей."))
            self.list_area.update()
        finally:
            if conn:
                try:
                    conn.close()
                except:
                    pass # Игнорируем ошибки закрытия

    def _on_detal_selected(self, e: ft.ControlEvent):
        """Обработчик выбора детали из списка."""
        # Получаем имя детали
        control = e.control
        selected_detal_data = control.data # Используем data из ListTile
        if not selected_detal_data or not isinstance(selected_detal_data, dict):
            print("Ошибка: Нет данных о выбранной детали")
            return

        selected_detal_name = selected_detal_data.get("name")
        selected_detal_id = selected_detal_data.get("id")

        if not selected_detal_name:
            print("Ошибка: Имя выбранной детали пусто")
            return

        print(f"Выбрана деталь для загрузки: {selected_detal_name} (ID: {selected_detal_id})")

        # Закрываем диалог
        # self._on_close_dialog(self.page)

        # Загружаем деталь из базы данных
        detal_data = self._load_detal_data_from_db(selected_detal_name)
        if detal_data is None:
            print(f"Не удалось загрузить данные детали '{selected_detal_name}' из базы данных.")
            show_snackbar(self.page, f"Ошибка загрузки детали '{selected_detal_name}'", bgcolor=ft.Colors.RED_700)
            return

        # Восстанавливаем деталь из данных
        canvas = None # Или попробовать другой способ получить канвас
        if hasattr(self.page, 'container') and hasattr(self.page.container, 'canvas'):
            canvas = self.page.container.canvas
        else:
            print("Ошибка: Не удалось получить доступ к canvas")
            show_snackbar(self.page, "Ошибка: Canvas недоступен", bgcolor=ft.Colors.RED_700)
            return

        new_detal = Detal.from_dict(self.page, detal_data)
        new_detal.canvas = canvas # Явно устанавливаем канвас

        # Заменяем текущую деталь на новую
        self.page.detal = new_detal
        print("Текущая деталь заменена")

        # Перерисовываем деталь на канвасе
        new_detal.draw_detal()
        print("Деталь перерисована на канвасе")

        # *** АВТОМАТИЧЕСКОЕ ЦЕНТРИРОВАНИЕ ПОСЛЕ ЗАГРУЗКИ ***
        if hasattr(new_detal.canvas, 'center_content'):
            new_detal.canvas.center_content()
            print("Деталь автоматически центрирована после загрузки.")
        else:
            print("WARNING: Canvas does not have center_content method")

        # Вызываем callback успеха, если он задан
        if self.selected_callback:
            self.selected_callback(new_detal)

        print(f"Деталь '{detal_data.get('name', 'Без имени')}' успешно загружена из базы данных.")

    def _load_detal_data_from_db(self, detal_name: str):
        """Загружает данные детали из базы данных по имени."""
        print(f"Загрузка данных детали '{detal_name}' из базы данных...")
        conn = None
        try:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            cursor.execute("SELECT data FROM detals WHERE name = ?", (detal_name,))
            result = cursor.fetchone()
            if result:
                detal_data_json = result[0]
                detal_data = json.loads(detal_data_json)
                print(f"Данные детали '{detal_name}' успешно загружены из базы данных.")
                return detal_data
            else:
                print(f"Деталь с именем '{detal_name}' не найдена в базе данных.")
                return None
        except sqlite3.Error as error:
            error_msg = f"Ошибка БД при загрузке детали: {error}"
            print(error_msg)
            show_snackbar(self.page, error_msg, bgcolor=ft.Colors.RED_700)
            return None
        except Exception as error:
            error_msg = f"Неожиданная ошибка при загрузке детали: {error}"
            print(error_msg)
            show_snackbar(self.page, error_msg, bgcolor=ft.Colors.RED_700)
            return None
        finally:
            if conn:
                try:
                    conn.close()
                except:
                    pass # Игнорируем ошибки закрытия

    def _confirm_delete_detail(self, page, detal_id: int):
        """Открывает диалог подтверждения удаления детали."""
        print(f"Подтверждение удаления детали ID: {detal_id}")

        def close_confirm_dialog(e):
            if confirm_dialog in page.overlay:
                page.overlay.remove(confirm_dialog)
                page.update()

        def delete_detail(e):
            # Удаляем деталь из базы данных
            conn = None
            try:
                conn = sqlite3.connect(DB_PATH)
                cursor = conn.cursor()
                cursor.execute("DELETE FROM detals WHERE id = ?", (detal_id,))
                conn.commit()
                if cursor.rowcount > 0:
                    print(f"Деталь ID {detal_id} успешно удалена из базы данных.")
                    show_snackbar(page, "Деталь успешно удалена.")
                else:
                    print(f"Деталь ID {detal_id} не найдена для удаления.")
                    show_snackbar(page, "Деталь не найдена.", bgcolor=ft.Colors.YELLOW_700)
            except sqlite3.Error as error:
                error_msg = f"Ошибка БД при удалении: {error}"
                print(error_msg)
                show_snackbar(page, error_msg, bgcolor=ft.Colors.RED_700)
            except Exception as ex:
                error_msg = f"Неожиданная ошибка при удалении: {ex}"
                print(error_msg)
                show_snackbar(page, error_msg, bgcolor=ft.Colors.RED_700)
            finally:
                if conn:
                    try:
                        conn.close()
                    except:
                        pass # Игнорируем ошибки закрытия
                close_confirm_dialog(e)

            # Обновляем список деталей, передавая page
            self._load_detal_list(page)

        # Создаем диалоговое окно подтверждения и добавляем его в overlay
        confirm_dialog = ft.Container(
            content=ft.Card(
                content=ft.Container(
                    content=ft.Column(
                        controls=[
                            ft.Text("Подтверждение удаления", size=20, weight=ft.FontWeight.BOLD),
                            ft.Text("Вы уверены, что хотите удалить эту деталь?"),
                            ft.Row(
                                controls=[
                                    ft.TextButton("Удалить", on_click=delete_detail),
                                    ft.TextButton("Отмена", on_click=close_confirm_dialog),
                                ],
                                alignment=ft.MainAxisAlignment.END,
                            ),
                        ],
                        spacing=20,
                        tight=True,  # Убирает лишние отступы внутри Column
                    ),
                    padding=20,
                )
            ),
            # Убираем expand=True, чтобы Card не растягивался на весь экран
            # alignment=ft.alignment.center, # Не нужно, так как Card сам по себе контейнер
            width=400,  # Фиксированная ширина
            height=200, # Фиксированная высота
            left=(page.width - 400) / 2,  # Центрируем по горизонтали
            top=(page.height - 200) / 2, # Центрируем по вертикали
            # Анимации
            animate_opacity=300,
            animate_scale=300,
            opacity=0,
            scale=0.8,
        )

        page.overlay.append(confirm_dialog)
        page.update() # Обновляем, чтобы confirm_dialog был в page.overlay до анимации

        # Анимация появления
        confirm_dialog.opacity = 1
        confirm_dialog.scale = 1
        page.update()
        
    @staticmethod
    def load_detal_by_name(page, selected_detal_name: str, on_success_callback=None):
        """Статический метод для загрузки детали по имени.
        Может использоваться из любого места приложения."""
        if not page:
            print("Ошибка: page равен None в load_detal_by_name")
            return None

        print(f"Начало загрузки детали по имени: {selected_detal_name}")
        conn = None
        try:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            cursor.execute("SELECT data FROM detals WHERE name = ?", (selected_detal_name,))
            result = cursor.fetchone()
            if result:
                detal_data_json = result[0]
                detal_data = json.loads(detal_data_json)

                # Восстанавливаем деталь из данных
                canvas = None # Или попробовать другой способ получить канвас
                if hasattr(page, 'container') and hasattr(page.container, 'canvas'):
                    canvas = page.container.canvas
                else:
                    print("Ошибка: Не удалось получить доступ к canvas")
                    show_snackbar(page, "Ошибка: Canvas недоступен", bgcolor=ft.Colors.RED_700)
                    return None

                new_detal = Detal.from_dict(page, detal_data)
                new_detal.canvas = canvas # Явно устанавливаем канвас

                # Заменяем текущую деталь на новую
                page.detal = new_detal
                print("Текущая деталь заменена")

                # Перерисовываем деталь на канвасе
                new_detal.draw_detal()
                print("Деталь перерисована на канвасе")

                # *** АВТОМАТИЧЕСКОЕ ЦЕНТРИРОВАНИЕ ***
                # Центрирование после загрузки детали
                if hasattr(new_detal.canvas, 'center_content'):
                    new_detal.canvas.center_content()
                    print("Деталь автоматически центрирована после загрузки (в статическом методе).")
                else:
                    print("WARNING: Canvas does not have center_content method")

                # Вызываем callback успеха, если он задан
                if on_success_callback:
                    on_success_callback(new_detal)

                print(f"Деталь '{detal_data.get('name', 'Без имени')}' успешно загружена из базы данных.")
                return new_detal
            else:
                error_msg = "Ошибка: Деталь не найдена в базе данных."
                print(error_msg)
                show_snackbar(page, error_msg, bgcolor=ft.Colors.RED_700)
                return None
        except sqlite3.Error as error:
            error_msg = f"Ошибка БД при загрузке детали: {error}"
            print(error_msg)
            show_snackbar(page, error_msg, bgcolor=ft.Colors.RED_700)
            return None
        except Exception as error:
            error_msg = f"Неожиданная ошибка при загрузке детали: {error}"
            print(error_msg)
            show_snackbar(page, error_msg, bgcolor=ft.Colors.RED_700)
            return None
        finally:
            if conn:
                try:
                    conn.close()
                except:
                    pass # Игнорируем ошибки закрытия
