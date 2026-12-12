# views/app_initializer.py
import flet as ft
import urllib.parse
import io
import base64 # <-- Импортируем стандартный модуль base64
import qrcode
from PIL import Image as PILImage
from utils.views import show_snackbar

# --- ИМПОРТИРУЕМ НОВУЮ ПАНЕЛЬ ---
from .information_panel import InformationPanel
# --- --- --- --- --- --- --- --- --- --- ---


class AppInitializer:
    def __init__(self, page: ft.Page, container):
        self.page = page
        self.container = container  # Контейнер с зависимостями
        self.page.title = "Чертёжник"
        self.page.theme_mode = ft.ThemeMode.DARK
        self.page.mode_editing = False
        # --- ИНИЦИАЛИЗАЦИЯ АТРИБУТА ДЛЯ ДИАЛОГА ---
        self.share_dialog_container = None # Теперь это будет Container с Card
        # ---
        self.share_button = None

        # --- СОЗДАЁМ КНОПКУ ДЛЯ ИНФОРМАЦИОННОЙ ПАНЕЛИ ---
        self.information_button = ft.IconButton(
            icon=ft.Icons.INFO,
            tooltip="Информация",
            on_click=self.toggle_information_panel
        )
        # --- --- --- --- --- --- --- --- --- --- --- --- ---


    def initialize_components(self):
        """Инициализирует все основные компоненты приложения."""
        # Используем зависимости из контейнера
        self.canvas = self.container.canvas
        self.draw_area = self.container.draw_area
        # self.settings_panel = self.container.settings_panel # БОЛЬШЕ НЕ ИНИЦИАЛИЗИРУЕТСЯ ТАК
        self.search_panel = self.container.search_panel
        self.tools_edit_panel = self.container.tools_edit_panel
        self.properties_panel = self.container.properties_panel  # Инициализируем панель свойств

        # Добавляем панель свойств в overlay
        self.page.overlay.append(self.properties_panel)
        
        # Инициализация page.selected_point
        self.page.selected_point = None  # Инициализируем выделенную точку

        # Кнопки управления
        self.editing_button = ft.IconButton(
            icon=ft.Icons.REMOVE_RED_EYE_OUTLINED,
            on_click=self.switch_editing_event
        )
        self.search_button = ft.IconButton(
            icon=ft.Icons.SEARCH,
            on_click=self.toggle_search_panel
        )
        self.share_button = ft.IconButton(
            icon=ft.Icons.SHARE, # Используем стандартную иконку "поделиться"
            tooltip="Поделиться деталью",
            on_click=self._on_share_click, # Назначаем обработчик
        )
        self.settings_button = ft.IconButton(
            icon=ft.Icons.SETTINGS,
            tooltip="Настройки",
            on_click=self.toggle_settings_panel
        )
        # --- БОЛЬШЕ НЕ СОЗДАЁМ switch_theme ---
        # self.switch_theme = ft.IconButton(
        #     icon=ft.Icons.DARK_MODE,
        #     on_click=self.toggle_theme
        # )
        # --- --- --- --- --- --- --- --- --- --- ---

        # ИНИЦИАЛИЗАЦИЯ settings_panel ЧЕРЕЗ КОНТЕЙНЕР, ПЕРЕДАВ КНОПКУ
        # --- ПЕРЕДАЁМ КНОПКУ ПЕРЕКЛЮЧЕНИЯ ТЕМЫ ВМЕСТО information_button ---
        # Создаём кнопку переключения темы
        self.switch_theme_button = ft.IconButton(
            icon=ft.Icons.DARK_MODE if self.page.theme_mode == ft.ThemeMode.LIGHT else ft.Icons.LIGHT_MODE,
            tooltip="Переключить тему",
            on_click=self.toggle_theme
        )
        self.container.initialize_settings_panel(switch_theme_button=self.switch_theme_button, on_close_callback=self.toggle_settings_panel)
        # --- --- --- --- --- --- --- --- --- --- --- --- - 
        # Теперь self.settings_panel доступен через контейнер
        self.settings_panel = self.container.settings_panel

        # --- ИНИЦИАЛИЗАЦИЯ ИНФОРМАЦИОННОЙ ПАНЕЛИ ---
        # --- ПЕРЕДАЁМ МЕТОД ЗАКРЫТИЯ, А НЕ ПЕРЕКЛЮЧЕНИЯ ---
        self.container.initialize_information_panel(self.information_button, self.close_information_panel)
        # --- --- --- --- --- --- --- --- --- --- --- --- --- 
        self.information_panel = self.container.information_panel
        self.page.overlay.append(self.information_panel)
        # --- --- --- --- --- --- --- --- --- --- --- --- ---


        # Обработчик изменения размеров
        self.page.on_resize = self.on_resize

    # --- НОВЫЙ МЕТОД: Переключение темы ---
    def toggle_theme(self, e):
        """Переключает тему приложения."""
        if self.page.theme_mode == ft.ThemeMode.LIGHT:
            self.page.theme_mode = ft.ThemeMode.DARK
            self.switch_theme_button.icon = ft.Icons.LIGHT_MODE
        else:
            self.page.theme_mode = ft.ThemeMode.LIGHT
            self.switch_theme_button.icon = ft.Icons.DARK_MODE
        self.page.update()
    # --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- ---


    # --- НОВЫЙ МЕТОД: Создание и открытие диалога через overlay ---
    def _open_share_dialog(self, url):
        """Открывает диалоговое окно с ссылкой для копирования и QR-кодом (через page.overlay)."""
        detal = self.page.detal
        detal_name = getattr(detal, 'name', 'Без имени') # Получаем имя детали

        # Генерация QR-кода
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(url)
        qr.make(fit=True)

        # Создание изображения PIL
        qr_img_pil = qr.make_image(fill_color="black", back_color="white").convert('RGB')

        # Сохранение изображения в байтовый поток
        img_byte_arr = io.BytesIO()
        qr_img_pil.save(img_byte_arr, format='PNG')
        img_byte_arr.seek(0)
        qr_image_data = img_byte_arr.read()

        # --- ИСПРАВЛЕНИЕ 2: Кодируем байты в base64 строку ТОЛЬКО ДЛЯ src_base64 ---
        qr_image_base64 = base64.b64encode(qr_image_data).decode('utf-8')
        # ---
        print(f"DEBUG: QR Base64 length: {len(qr_image_base64)}") # Для отладки, можно убрать позже

        # --- НОВОЕ: Функция для копирования URL при клике на QR-код ---
        def copy_url_on_qr_click(e):
            self.page.set_clipboard(url)
            show_snackbar(self.page, "Ссылка скопирована в буфер обмена", bgcolor=ft.Colors.BLUE_400)
        # ---

        # Создание объекта Image из Flet - используем src_base64
        qr_flet_image = ft.Image(
            src_base64=qr_image_base64, # <-- Передаём только base64 строку
            width=200,  # Установите желаемый размер
            height=200,
            fit=ft.ImageFit.CONTAIN,
            # border_radius=ft.border_radius.all(5), # Опционально: скругление углов
            # --- УБРАЛИ on_click из Image ---
            # on_click=copy_url_on_qr_click # <-- Назначаем функцию копирования
            # --- --- --- --- --- --- --- --- ---
        )

        # --- ОБЕРТКА Image В GestureDetector ---
        qr_clickable = ft.GestureDetector(
            content=qr_flet_image,
            on_tap=copy_url_on_qr_click, # <-- Назначаем функцию копирования на клик
        )
        # --- --- --- --- --- --- --- --- --- ---


        # --- Закрытие предыдущего диалога ---
        if self.share_dialog_container and self.share_dialog_container in self.page.overlay:
            self.page.overlay.remove(self.share_dialog_container)
            self.page.update()

        def close_dlg(e):
            if self.share_dialog_container and self.share_dialog_container in self.page.overlay:
                self.page.overlay.remove(self.share_dialog_container)
                self.page.update()

        def copy_to_clipboard(e):
            # Копируем текст из поля ввода в буфер обмена
            full_text_to_copy = f"{self.share_url_field.value}"
            self.page.set_clipboard(full_text_to_copy) # Копируем название + ссылку
            show_snackbar(self.page, "Ссылка скопированы в буфер обмена", bgcolor=ft.Colors.BLUE_400)

        # Поле ввода (только для чтения) для ссылки
        self.share_url_field = ft.TextField(
            value=url,
            read_only=True,
            expand=True,
            on_focus=copy_to_clipboard # Копируем при клике/фокусе
        )

        # Кнопка "Закрыть"
        close_button = ft.ElevatedButton("Закрыть", on_click=close_dlg)

        # Кнопка "Копировать"
        copy_button = ft.ElevatedButton("Копировать", on_click=copy_to_clipboard)

        # Содержимое диалога (внутри Column, внутри Card)
        dialog_content = ft.Column(
            controls=[
                ft.Text("Поделиться деталью", weight=ft.FontWeight.BOLD), # Заголовок
                ft.Text(f"Название: {detal_name}", size=14), # Название детали
                ft.Divider(), # Разделитель
                ft.Row( # Горизонтальный ряд для поля и кнопки копирования
                    controls=[
                        self.share_url_field,
                        copy_button,
                    ],
                    vertical_alignment=ft.CrossAxisAlignment.CENTER, # Выравнивание по центру
                ),
                ft.Divider(), # Разделитель
                ft.Text("QR-код:", size=12), # Подпись к QR-коду
                ft.Container( # Контейнер для QR-кода, чтобы можно было центрировать или добавить отступы
                    content=qr_clickable, # <-- Передаём GestureDetector вместо Image
                    alignment=ft.alignment.center, # Центрируем QR-код внутри контейнера
                    padding=10, # Отступы внутри контейнера
                ),
                close_button,
            ],
            # spacing=10, # Отступы между элементами
            # tight=True, # Уменьшить высоту до минимума
            scroll=ft.ScrollMode.AUTO, # Добавить прокрутку, если контент большой
            horizontal_alignment=ft.CrossAxisAlignment.CENTER, # Центрируем элементы по горизонтали
        )

        # Карточка (Card) с содержимым
        dialog_card = ft.Card(
            content=ft.Container(
                content=dialog_content,
                padding=20,
            ),
            # width=400, # Опционально: зафиксировать ширину
            # height=600, # Опционально: зафиксировать высоту
        )

        # Контейнер для диалога (Stack), чтобы центрировать Card и добавить фон
        self.share_dialog_container = ft.Stack(
            controls=[
                # Фоновый прозрачный контейнер
                ft.Container(
                    bgcolor=ft.Colors.BLACK,
                    opacity=0.5, # Затемнение фона: 50% прозрачности
                    expand=True, # Занимает всё пространство Stack
                ),
                # Контейнер с Card (диалогом), который будет отцентрирован
                ft.Container(
                    content=dialog_card,
                    alignment=ft.alignment.center, # Центрируем Card
                    expand=True, # Stack растягивается на весь overlay
                ),
            ]
        )

        # Добавляем контейнер в page.overlay
        self.page.overlay.append(self.share_dialog_container)
        self.page.update()
        # ---


    def switch_editing_event(self, e):
        """Переключение режима редактирования."""
        # Проверка, что editing_button существует
        if not hasattr(self, 'editing_button') or not self.editing_button:
            print("Ошибка: editing_button не инициализирована")
            return

        if self.editing_button.icon == ft.Icons.REMOVE_RED_EYE_OUTLINED:
            self.editing_button.icon = ft.Icons.REBASE_EDIT # Или правильная иконка для режима редактирования
            self.page.mode_editing = True
            # Открываем панель инструментов
            if hasattr(self, 'tools_edit_panel') and self.tools_edit_panel:
                self.tools_edit_panel.open()
            show_snackbar(self.page, "Редактирование включено...", bgcolor=ft.Colors.GREEN_400)
        else:
            self.editing_button.icon = ft.Icons.REMOVE_RED_EYE_OUTLINED
            self.page.mode_editing = False
            # Закрываем панель инструментов
            if hasattr(self, 'tools_edit_panel') and self.tools_edit_panel:
                self.tools_edit_panel.close()
            show_snackbar(self.page, "Редактирование выключено...", bgcolor=ft.Colors.RED_400)

        try:
            self.page.update()
        except Exception as page_update_error:
            print(f"Ошибка обновления страницы в switch_editing_event: {page_update_error}")

    def close_tools_edit_panel(self):
        """Закрытие панели инструментов редактирования."""
        if self.tools_edit_panel.is_open:
            self.tools_edit_panel.close()

    def toggle_search_panel(self, e):
        """Открытие панели поиска."""
        if not self.search_panel.is_open:
            # Если панель закрыта, откроем её
            self.search_panel.open()
            # Обновляем результаты и симулируем ввод
            self.search_panel.refresh_results()
            self.search_panel.simulate_input()
        else:
            # Если панель уже открыта, закроем её
            self.search_panel.close()

    def _on_share_click(self, e):
        """Обработчик нажатия на кнопку 'Поделиться'."""
        print("Кнопка 'Поделиться' нажата.")

        detal = self.page.detal
        if not detal.points and not detal.lines: # Если список точек пуст И список линий пуст
            # Если деталь пуста (нет точек и линий), показываем уведомление
            show_snackbar(self.page, "Загрузите деталь", bgcolor=ft.Colors.YELLOW_700) # Желтое уведомление
            print("Ошибка: Деталь пуста (нет точек и линий).")
            return # Выходим из функции, не выполняя дальнейших действий

        detal_uuid = detal.get_uuid() # Получаем UUID из объекта детали
        if not detal_uuid:
             show_snackbar(self.page, "Не удалось получить UUID детали.", bgcolor=ft.Colors.RED_700)
             print("Ошибка: UUID детали пуст или None.")
             return

        # --- ИЗМЕНЕНИЕ: Формируем обычную ссылку ---
        share_url = f"https://klmn.deviklab.ru/detal/{detal_uuid}"
        # ---
        print(f"Сформированная ссылка для отправки: {share_url}")

        # --- НОВОЕ: Открываем диалог с ссылкой ---
        self._open_share_dialog(share_url)
        # ---

    def toggle_settings_panel(self, e):
        """Переключение панели настроек."""
        if self.search_panel.is_open:
            self.search_panel.close()
        self.settings_panel.toggle()

    def close_settings_panel(self):
        """Закрывает панель настроек."""
        if self.settings_panel.is_open:
            self.settings_panel.close()

    def close_search_panel(self):
        """Закрывает панель поиска."""
        if self.search_panel.is_open:
            self.search_panel.close()

    def close_properties_panel(self):
        """Закрывает панель свойств."""
        if hasattr(self.container, "properties_panel") and self.container.properties_panel.is_open:
            self.container.properties_panel.close()

    def toggle_information_panel(self, e):
        """Открытие/закрытие информационной панели."""
        # --- ЗАКРЫВАЕМ ДРУГИЕ ПАНЕЛИ ПЕРЕД ОТКРЫТИЕМ ИНФОРМАЦИОННОЙ ---
        # Проверяем, открыта ли панель поиска, и закрываем её
        if self.search_panel.is_open:
            self.search_panel.close()
        # Проверяем, открыта ли панель настроек, и закрываем её
        if self.settings_panel.is_open:
            self.settings_panel.close()
        # Проверяем, открыта ли панель инструментов, и закрываем её
        if self.tools_edit_panel.is_open:
            self.tools_edit_panel.close()
        # Проверяем, открыта ли панель свойств детали, и закрываем её
        if hasattr(self.container, 'properties_detal_panel') and self.container.properties_detal_panel.is_open:
            self.container.properties_detal_panel.close()
        # Проверяем, открыта ли панель свойств, и закрываем её
        if self.properties_panel.is_open:
            self.properties_panel.close()
        # --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- ---
        
        if not self.information_panel.is_open:
            # Если панель закрыта, откроем её
            self.information_panel.open()
        else:
            # Если панель уже открыта, закроем её
            self.information_panel.close()

    # --- НОВЫЙ МЕТОД: ЗАКРЫТИЕ ИНФОРМАЦИОННОЙ ПАНЕЛИ ---
    def close_information_panel(self, e=None):
        """Просто закрывает информационную панель."""
        if self.information_panel and self.information_panel.is_open:
            self.information_panel.close()
    # --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- ---


    def on_resize(self, e=None, width=None, height=None):
        """Обработчик изменения размеров окна."""
        if e:
            width, height = e.width, e.height
        else:
            width, height = self.page.width, self.page.height

        # Установка флага узкого экрана
        self.page.narrow_screen = width <= 600

        # Обновление видимости кнопок в зависимости от ширины экрана
        if hasattr(self, 'editing_button'):
            self.editing_button.visible = not self.page.narrow_screen
        if hasattr(self.container, 'properties_detal_panel') and hasattr(self.container.properties_detal_panel, 'save_button'):
            self.container.properties_detal_panel.save_button.visible = not self.page.narrow_screen

        # --- ИСПРАВЛЕНИЕ: Обновление размера settings_panel через container ---
        if hasattr(self.container, 'settings_panel') and self.container.settings_panel:
            self.container.settings_panel.update_size(width, height)
        # --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- --- ---

        self.search_panel.update_size(width, height)
        self.canvas.update_size(width, height)
        self.properties_panel.update_size(width, height)  # Обновляем размеры панели свойств
        # --- ОБНОВЛЯЕМ РАЗМЕР ИНФОРМАЦИОННОЙ ПАНЕЛИ ---
        self.information_panel.update_size(width, height)
        # --- --- --- --- --- --- --- --- --- --- --- --- ---
        self.page.update()
