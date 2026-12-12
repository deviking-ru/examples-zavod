# views/properties_panel.py
import flet as ft
from utils.views import show_snackbar
from .left_opacity_panel import LeftOpacityPanel

class PropertiesPanel(LeftOpacityPanel):
    def __init__(self, page, on_close):
        super().__init__(on_close)
        self.page = page
        self.current_line = None
        self.current_angle = None
        self.current_label = None
        self._init_ui()

    def _init_ui(self):
        """Инициализация пользовательского интерфейса"""
        # Заголовок (фиксированный вверху)
        self.header = ft.Container(
            content=ft.Text("Свойства", size=24, weight=ft.FontWeight.BOLD),
            alignment=ft.alignment.center,
            padding=10,
            bgcolor=ft.Colors.BLUE_GREY_800,
        )

        # Основная секция с прокруткой
        self.scrollable_body = ft.Column(
            scroll=ft.ScrollMode.AUTO,
            expand=True,
            spacing=10,
        )

        # Поле для ввода значения свойства
        self.property_input = ft.TextField(
            hint_text="Введите значение...",
            width=250,
            border_color=ft.Colors.BLUE_GREY_400,
            focused_border_color=ft.Colors.BLUE_ACCENT,
        )

        # --- НОВОЕ: Выпадающий список для позиции текста длины ---
        self.position_dropdown = ft.Dropdown(
            label="Позиция текста длины",
            options=[
                ft.dropdown.Option(key="above", text="Сверху линии"), # Исправлено: ключ первым
                ft.dropdown.Option(key="below", text="Снизу линии"), # Исправлено: ключ первым
            ],
            value='above', # Значение по умолчанию
            width=250,
            visible=False, # Изначально скрыт, показывается только для линий
        )
        # --- КОНЕЦ НОВОГО ---

        # Секция с настройками вальцовок (будет заполняться динамически)
        self.valc_container = ft.Column(
            visible=False,
            spacing=10,
        )

        # --- ИЗМЕНЕНИЕ: Создаём ft.Column с отступом между property_input и position_dropdown ---
        # Группируем поле ввода и выпадающий список в отдельную колонку
        self.input_and_dropdown_section = ft.Column(
            controls=[
                ft.Text("Значение:", size=16),
                self.property_input,
                # --- НОВОЕ: Добавляем выпадающий список ---
                self.position_dropdown,
                # --- КОНЕЦ НОВОГО ---
            ],
            spacing=10 # <-- Отступ между элементами: 10 пикселей между property_input и position_dropdown
        )
        # --- КОНЕЦ ИЗМЕНЕНИЯ ---

        # Добавляем элементы в основную секцию
        self.scrollable_body.controls.extend([
            self.input_and_dropdown_section, # <-- ДОБАВЛЕНО
            self.valc_container,
        ])

        # Подвал с кнопками (фиксированный внизу)
        self.footer = ft.Container(
            content=ft.Row(
                controls=[
                    ft.ElevatedButton(
                        "Ok",  # Меняем надпись на OK
                        on_click=self._handle_save,
                        icon=ft.Icons.SAVE,
                        expand=True,
                    ),
                    ft.ElevatedButton(
                        "Закрыть",
                        on_click=self.close,
                        icon=ft.Icons.CANCEL,
                        expand=True,
                    ),
                ],
                spacing=10,
            ),
            padding=10,
            bgcolor=ft.Colors.BLUE_GREY_800,
        )

        # Основной контейнер панели
        self.content = ft.Column(
            controls=[
                self.header,        # Фиксированный заголовок
                self.scrollable_body, # Прокручиваемая основная секция
                self.footer,        # Фиксированный подвал
            ],
            spacing=0,
            expand=True,
        )
    
    def _on_valc_checkbox_change(self, e):
        self.valc_type_dropdown.visible = self.valc_checkbox.value
        self.valc_length_field.visible = self.valc_checkbox.value
        self.update()

    def _open_panel(self):
        self.offset = ft.Offset(0, 0)
        self.is_open = True
        self.update()

    def open(self, label: str, line=None, angle=None):
        self.current_label = label
        self.current_line = line
        self.current_angle = angle

        if label == "линии" and line:
            self._init_line_properties(line)
        elif label == "угол" and angle:
            self._init_angle_properties(angle)
        
        self._open_panel()

    def _init_line_properties(self, line):
        self.header.content.value = "Свойства линии"
        self.property_input.suffix = ft.Text("мм.")
        self.property_input.value = str(getattr(line, 'nominal_length', 0))

        # --- НОВОЕ: Устанавливаем значение выпадающего списка и делаем его видимым ---
        self.position_dropdown.visible = True
        self.position_dropdown.value = getattr(line, 'length_text_position', 'above')
        # --- КОНЕЦ НОВОГО ---

        is_edge, available_positions = self.page.detal.is_edge_line(line)
        is_single_line = len(self.page.detal.lines) == 1
        
        # Очищаем предыдущие элементы
        self.valc_container.controls.clear()
        self.valc_container.visible = is_edge
        
        if is_edge:
            valcs = getattr(self.page.detal, 'valcs', [])
            
            if is_single_line:
                # Для одиночной линии - обе позиции доступны
                start_valc = next((v for v in valcs if v.line == line and v.position == "start"), None)
                end_valc = next((v for v in valcs if v.line == line and v.position == "end"), None)
                
                # Секция для вальцовки в начале линии
                self.start_valc_check = ft.Checkbox(label="Вальцовка в начале линии", value=start_valc is not None)
                self.start_valc_type = ft.Dropdown(
                    options=[
                        ft.dropdown.Option(key="paint", text="По краске (вверх)"), # Исправлено
                        ft.dropdown.Option(key="primer", text="По грунту (вниз)"), # Исправлено
                    ],
                    value="paint" if not start_valc or start_valc.valc_type == "paint" else "primer", # Используем ключ
                    width=250
                )
                self.start_valc_length = ft.TextField(
                    label="Длина вальцовки (мм)",
                    value=str(start_valc.valc_length) if start_valc else "10",
                    width=250
                )
                
                # Секция для вальцовки в конце линии
                self.end_valc_check = ft.Checkbox(label="Вальцовка в конце линии", value=end_valc is not None)
                self.end_valc_type = ft.Dropdown(
                    options=[
                        ft.dropdown.Option(key="paint", text="По краске (вверх)"), # Исправлено
                        ft.dropdown.Option(key="primer", text="По грунту (вниз)"), # Исправлено
                    ],
                    value="paint" if not end_valc or end_valc.valc_type == "paint" else "primer", # Используем ключ
                    width=250
                )
                self.end_valc_length = ft.TextField(
                    label="Длина вальцовки (мм)",
                    value=str(end_valc.valc_length) if end_valc else "10",
                    width=250
                )
                
                self.valc_container.controls.extend([
                    ft.Divider(height=20),
                    ft.Text("Настройки вальцовок:", weight=ft.FontWeight.BOLD),
                    self.start_valc_check,
                    ft.Row([ft.Text("Тип:"), self.start_valc_type]),
                    self.start_valc_length,
                    self.end_valc_check,
                    ft.Row([ft.Text("Тип:"), self.end_valc_type]),
                    self.end_valc_length
                ])
            else:
                # Для соединенных линий - только доступные позиции
                for position in available_positions:
                    existing_valc = next((v for v in valcs if v.line == line and v.position == position), None)
                    
                    valc_checkbox = ft.Checkbox(
                        label=f"Вальцовка ({position})", 
                        value=existing_valc is not None,
                        key=f"valc_check_{position}"
                    )
                    valc_type_dropdown = ft.Dropdown(
                        options=[
                            ft.dropdown.Option(key="paint", text="По краске (вверх)"), # Исправлено
                            ft.dropdown.Option(key="primer", text="По грунту (вниз)"), # Исправлено
                        ],
                        value="paint" if not existing_valc or existing_valc.valc_type == "paint" else "primer", # Используем ключ
                        width=250,
                        key=f"valc_type_{position}"
                    )
                    valc_length_field = ft.TextField(
                        label=f"Длина вальцовки ({position}) мм",
                        value=str(existing_valc.valc_length) if existing_valc else "10",
                        width=250,
                        key=f"valc_length_{position}"
                    )
                    
                    self.valc_container.controls.extend([
                        ft.Divider(height=20),
                        valc_checkbox,
                        ft.Row([ft.Text("Тип:"), valc_type_dropdown]),
                        valc_length_field
                    ])
                                                                 
    def _init_angle_properties(self, angle):
        self.header.content.value = "Свойства угла"
        self.property_input.suffix = ft.Text("°")
        self.property_input.value = str(getattr(angle, 'external_angle_deg', 90))
        # --- НОВОЕ: Скрываем выпадающий список для углов ---
        self.position_dropdown.visible = False
        # --- КОНЕЦ НОВОГО ---
        self.valc_container.visible = False

    def _handle_save(self, e):
        if not self.current_label:
            return

        try:
            if self.current_label == "линии" and self.current_line:
                self._save_line_properties()
            elif self.current_label == "угол" and self.current_angle:
                self._save_angle_properties()
        finally:
            self.close()

    def _save_line_properties(self):
        new_length = float(self.property_input.value)
        self.current_line.changes_nominal_length(new_length)

        # --- НОВОЕ: Сохраняем выбранную позицию текста длины ---
        # Убедимся, что атрибут существует, и установим его значение
        setattr(self.current_line, 'length_text_position', self.position_dropdown.value)
        # --- КОНЕЦ НОВОГО ---
        
        if self.valc_container.visible:
            # Сохраняем состояние перед изменениями для Undo
            self.page.detal.save_state()
            
            if len(self.page.detal.lines) == 1:
                # Обработка одиночной линии
                
                # Обрабатываем вальцовку в начале линии
                if self.start_valc_check.value:
                    start_type = self.start_valc_type.value # Используем ключ
                    start_length = float(self.start_valc_length.value)
                    
                    # Удаляем старую вальцовку
                    self.page.detal.valcs = [
                        v for v in self.page.detal.valcs 
                        if not (v.line == self.current_line and v.position == "start")
                    ]
                    
                    # Добавляем новую
                    if start_length > 0:
                        self.page.detal.add_valc(
                            line=self.current_line,
                            valc_type=start_type, # Используем ключ
                            valc_length=start_length,
                            position="start"
                        )
                else:
                    # Удаляем вальцовку если чекбокс выключен
                    self.page.detal.valcs = [
                        v for v in self.page.detal.valcs 
                        if not (v.line == self.current_line and v.position == "start")
                    ]
                
                # Обрабатываем вальцовку в конце линии
                if self.end_valc_check.value:
                    end_type = self.end_valc_type.value # Используем ключ
                    end_length = float(self.end_valc_length.value)
                    
                    # Удаляем старую вальцовку
                    self.page.detal.valcs = [
                        v for v in self.page.detal.valcs 
                        if not (v.line == self.current_line and v.position == "end")
                    ]
                    
                    # Добавляем новую
                    if end_length > 0:
                        self.page.detal.add_valc(
                            line=self.current_line,
                            valc_type=end_type, # Используем ключ
                            valc_length=end_length,
                            position="end"
                        )
                else:
                    # Удаляем вальцовку если чекбокс выключен
                    self.page.detal.valcs = [
                        v for v in self.page.detal.valcs 
                        if not (v.line == self.current_line and v.position == "end")
                    ]
            else:
                # Обработка соединенных линий
                is_edge, available_positions = self.page.detal.is_edge_line(self.current_line)
                
                for control in self.valc_container.controls:
                    if isinstance(control, ft.Checkbox) and "Вальцовка (" in control.label:
                        position = control.label.split("(")[1].split(")")[0]
                        if control.value and position in available_positions:
                            # Находим соответствующие элементы управления
                            type_dropdown = next(
                                c for c in self.valc_container.controls 
                                if isinstance(c, ft.Row) and c.controls[1].key == f"valc_type_{position}"
                            ).controls[1]
                            length_field = next(
                                c for c in self.valc_container.controls 
                                if isinstance(c, ft.TextField) and c.key == f"valc_length_{position}"
                            )
                            
                            valc_type = type_dropdown.value # Используем ключ
                            valc_length = float(length_field.value)
                            
                            # Удаляем старую вальцовку
                            self.page.detal.valcs = [
                                v for v in self.page.detal.valcs 
                                if not (v.line == self.current_line and v.position == position)
                            ]
                            
                            # Добавляем новую
                            if valc_length > 0:
                                self.page.detal.add_valc(
                                    line=self.current_line,
                                    valc_type=valc_type, # Используем ключ
                                    valc_length=valc_length,
                                    position=position
                                )
                        else:
                            # Удаляем вальцовку если чекбокс выключен
                            self.page.detal.valcs = [
                                v for v in self.page.detal.valcs 
                                if not (v.line == self.current_line and v.position == position)
                            ]
            
            self.page.detal.save_state()
            self.page.detal.draw_detal()
            show_snackbar(self.page, "Свойства линии сохранены")
                                                
    def _save_angle_properties(self):
        new_angle = float(self.property_input.value)
        if 0 < new_angle < 180:
            self.current_angle.update_angle(new_angle)
            self.page.detal.recalculate_angles()
            self.page.detal.compile_lines()
            self.page.detal.save_state()
            
            if self.page.detal.debug_mode:
                show_snackbar(self.page, "Угол успешно обновлен")
        else:
            show_snackbar(self.page, "Угол должен быть между 0 и 180 градусами")

    def close(self, e=None):
        self.offset = ft.Offset(-1, 0)
        self.is_open = False
        self.update()
        if hasattr(self, 'on_close') and self.on_close:
            self.on_close()

    def get_property_value(self):
        return self.property_input.value

    def is_valc_enabled(self):
        return self.valc_checkbox.value

    def get_valc_type(self):
        return self.valc_type_dropdown.value # Возвращаем ключ

    def get_valc_length(self):
        try:
            return float(self.valc_length_field.value)
        except ValueError:
            return 10.0

    def update_size(self, page_width, page_height):
        if page_width < 600:
            self.width = page_width
        else:
            self.width = 300
        
        self.height = page_height - 180
        self.top = (page_height - self.height) / 2 - 20
        
        if self.page:
            self.update()
