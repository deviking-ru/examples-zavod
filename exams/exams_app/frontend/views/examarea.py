import flet as ft
import requests
import logging
import random 
from datetime import datetime 
from core import show_snackbar
from styles import styleButtonNextAndEnd
from core import settings



loger = logging.getLogger('main')


class NameInputScreen(ft.Container):
    def __init__(self, page: ft.Page, on_submit):
        super().__init__(
            alignment=ft.alignment.center,
            padding=20,
            bgcolor=ft.Colors.GREY_900,
            border_radius=ft.border_radius.all(30),
            expand=True
        )
        self.page = page
        self.on_submit = on_submit

        # Поле ввода имени
        self.name_field = ft.TextField(
            label="Введите ваше имя",
            autofocus=True,
            width=300,
            border_color=ft.Colors.BLUE_700,
            focused_border_color=ft.Colors.BLUE_700,
        )

        # Кнопка подтверждения
        self.submit_button = ft.ElevatedButton(
            text="Начать экзамен",
            on_click=self.submit,
            width=200,
            bgcolor=ft.Colors.BLUE_700,
            color=ft.Colors.WHITE,
        )

        # Сообщение об ошибке
        self.error_message = ft.Text(
            value="",
            color=ft.Colors.RED,
            visible=False
        )

        # Основной контент
        self.content = ft.Column(
            controls=[
                ft.Text(
                    value="Перед началом экзамена",
                    size=24,
                    weight=ft.FontWeight.BOLD,
                    color=ft.Colors.WHITE
                ),
                ft.Text(
                    value="Пожалуйста, введите ваше имя",
                    size=16,
                    color=ft.Colors.WHITE
                ),
                self.name_field,
                self.submit_button,
                self.error_message
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=20
        )

    def submit(self, e):
        name = self.name_field.value.strip()
        if name:
            self.error_message.visible = False
            self.on_submit(name)  # Вызываем callback с именем
        else:
            self.error_message.value = "Пожалуйста, введите ваше имя"
            self.error_message.visible = True
        self.page.update()
            

class ExamList(ft.Container):
    def __init__(self, page: ft.Page, content=None, **kwargs):
        super().__init__(
            content=content,
            alignment=ft.alignment.center,
            bgcolor=ft.Colors.GREY_900,
            border_radius=ft.border_radius.all(30),
            expand=True,
            padding=20,
            **kwargs
        )
        self.page = page
        self.content = ft.Column(
                controls=[
                    ft.ExpansionPanelList(
                                expand=True,
                                elevation=2,
                                controls=self.load_exams(),
                            )
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                scroll=ft.ScrollMode.AUTO,
                height=600,
            )

    def load_exams(self):
        # self.page.splash = ft.ProgressBar()
        # self.page.update()        
        try:
            response = requests.get(f"{settings.API_ENDPOINTS_URL}", timeout=5)

            if response.status_code != 200:
                raise Exception(f"Ошибка сервера: {response.status_code}")
            if not response.content:
                raise Exception("Пустой ответ от сервера")
                        

            exams = response.json()
            
            return [
                ft.ExpansionPanel(
                    header=ft.ListTile(title=ft.Text(exam["name"], weight=ft.FontWeight.BOLD)),
                    content=ft.Container(
                        ft.Column([
                            ft.Text(f"Описание: {exam.get('description', 'Нет описания')}"),
                            ft.Text(f"Ограничение на время для выполнения теста (минуты): {exam.get('time_limit', 'Нет')}"),
                            ft.Row(  # Используем Row для центрирования кнопки
                                controls=[
                                    ft.ElevatedButton(
                                        "Начать экзамен",
                                        on_click=self.start_exam,
                                        data={
                                                "exam_id": exam["id"],
                                                "exam_name": exam["name"],
                                                },    
                                        width=200
                                    )
                                ],
                                alignment=ft.MainAxisAlignment.CENTER  
                            )

                        ], spacing=10),
                        padding=20
                    )
                ) for exam in exams
            ]
        except Exception as e:
            # Логируем ошибку для отладки
            print(f"Ошибка при загрузке экзаменов: {str(e)}")
            print(f"Ответ сервера: {response.text if 'response' in locals() else 'Нет ответа'}")
            show_snackbar(self.page, "Не удалось загрузить список экзаменов")
            return []
        finally:
            # self.page.splash = None
            self.page.update()        
        

    def start_exam(self, e):
        exam_id = e.control.data["exam_id"]
        exam_name = e.control.data["exam_name"]
        
        def start_with_name(name):
            self.page.views.append(
                ft.View(
                    route="/exam",
                    controls=[
                        ft.AppBar(
                            title=ft.Text(f"Экзамен: {exam_name}"),
                            automatically_imply_leading=False,
                            ),
                        ExamSession(
                            page=self.page, 
                            exam_id=exam_id,
                            user_name=name
                        )
                    ]
                )
            )
            self.page.update()

        # Переходим к экрану ввода имени
        self.page.views.append(
            ft.View(
                route="/name_input",
                controls=[
                    NameInputScreen(
                        page=self.page,
                        on_submit=start_with_name
                    )
                ]
            )
        )
        self.page.update()


class ExamSession(ft.Container):
    def __init__(self, page: ft.Page, exam_id: int, user_name: str, content=None, **kwargs):
        super().__init__(
            content=content,
            padding=20,
            alignment=ft.alignment.center,
            bgcolor=ft.Colors.GREY_900,
            border_radius=ft.border_radius.all(30),
            **kwargs
        )
        self.page = page
        self.user_name = user_name
        self.exam_id = exam_id
        self.questions = []
        self.shuffled_questions = []  
        self.current_question_index = 0        
        self.user_answers = {}
        self.started_at = datetime.now()
        

        # Элементы интерфейса
        self.question_text = ft.Text(
            size=20,
            weight=ft.FontWeight.BOLD,
            width=600,        # Ограничиваем ширину
        )
        self.question_text = ft.Text(size=20, weight=ft.FontWeight.BOLD)
        self.checkbox_group = ft.Column()
        self.counter_text = ft.Text()
        self.progress_bar = ft.ProgressBar(width=400)
        self.button_next = ft.Row(
            controls=[],
            alignment=ft.MainAxisAlignment.CENTER,
        )

        self.content = ft.Column(
            controls=[
                self.counter_text,
                self.progress_bar,
                self.question_text,
                ft.Container(  # Добавляем отступы для ответов
                    content=self.checkbox_group,
                    padding=ft.padding.only(left=10, top=10, bottom=10)
                ),
                self.button_next,
            ],
            spacing=20,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER
        )

        self.load_questions()

    def load_questions(self):
        try:
            response = requests.get(f"{settings.API_ENDPOINTS_URL}{self.exam_id}/questions/")
            if response.status_code != 200:
                raise Exception("Ошибка загрузки вопросов")
                
            self.questions = response.json()
            
            # Валидация структуры данных
            for question in self.questions:
                if 'id' not in question or 'answers' not in question:
                    raise Exception("Некорректная структура вопросов")

            # Перемешиваем вопросы
            self.shuffled_questions = self.questions.copy()
            random.shuffle(self.shuffled_questions) 

            # Перемешиваем ответы внутри каждого вопроса
            for question in self.shuffled_questions:
                random.shuffle(question['answers'])
        
            self.show_question()
            
        except Exception as e:
            show_snackbar(self.page, str(e))

    def update_progress(self):
        total = len(self.shuffled_questions)
        answered = len(self.user_answers)
        self.counter_text.value = f"Отвечено: {answered}/{total}"
        self.progress_bar.value = answered / total if total > 0 else 0  

    def show_question(self):
        question = self.shuffled_questions[self.current_question_index]
        question_id = str(question['id'])

        # Отображаем текст вопроса
        self.question_text.value = f"Вопрос {self.current_question_index + 1}: {question['text']}"

        # Восстанавливаем сохраненные ответы
        if question_id in self.user_answers:
            saved_answers = self.user_answers[question_id]
        else:
            saved_answers = []

        # Создаем чекбоксы для ответов
        checkboxes = []
        for answer in question['answers']:
            checkbox = ft.Checkbox(
                value=str(answer['id']) in saved_answers,
                data=str(answer['id'])
            )
        # Заменим label на отдельный текст с переносом
            checkbox_row = ft.Row(
                controls=[
                    checkbox,
                    ft.Markdown(
                        value = answer['text'],
                        extension_set = ft.MarkdownExtensionSet.COMMON_MARK,
                        width=self.page.width-100
                    )
                ],
                spacing=10,
                vertical_alignment=ft.CrossAxisAlignment.START
            )
            checkboxes.append(checkbox_row)       
        
        self.checkbox_group.controls = checkboxes
        self.button_next.controls.clear()

        # Обновляем текст кнопки для последнего вопроса
        if self.current_question_index == len(self.shuffled_questions) - 1:
            self.button_next.controls.append(ft.ElevatedButton(
                "Завершить экзамен",
                style=styleButtonNextAndEnd,
                on_click=self.submit_exam
            ))
        else:
            self.button_next.controls.append(ft.ElevatedButton(
                "Следующий вопрос",
                style=styleButtonNextAndEnd,
                on_click=self.next_question
            ))

        self.update_progress()
        self.page.update()

    def save_answer(self):
        question = self.shuffled_questions[self.current_question_index]
        question_id = str(question['id'])
        selected_answers = []        
    
        # Итерируемся по всем элементам управления в checkbox_group
        for control in self.checkbox_group.controls:
            # Каждый элемент управления - это Row с Checkbox и Text
            if isinstance(control, ft.Row) and len(control.controls) > 0:
                checkbox = control.controls[0]  # Checkbox всегда первый элемент в Row
                if isinstance(checkbox, ft.Checkbox) and checkbox.value:
                    selected_answers.append(str(checkbox.data))
        
        if selected_answers:
            self.user_answers[str(question_id)] = selected_answers
        
        return len(selected_answers)

    def next_question(self, e):
        if not self.save_answer():
            show_snackbar(self.page, "Пожалуйста, выберите правильный ответ.")
            return
        if self.current_question_index < len(self.questions) - 1:
            self.current_question_index += 1
            self.show_question()
            self.update_progress() 

    def prev_question(self, e):
        self.save_answer()
        if self.current_question_index > 0:
            self.current_question_index -= 1
            self.show_question()

    def format_timedelta(self, start_time: datetime, end_time: datetime) -> str:
        """
        Возвращает разницу между двумя datetime в текстовом виде.
        
        :param start_time: Начальное время (datetime).
        :param end_time: Конечное время (datetime).
        :return: Строка с разницей (например, "2 дня, 3 часа, 15 минут, 30 секунд").
        """

        def get_plural_form(n: int, singular: str, dual: str, plural: str) -> str:
            """
            Возвращает правильную форму слова для числа.
            
            :param n: Число.
            :param singular: Форма для единственного числа (1).
            :param dual: Форма для двойственного числа (2-4).
            :param plural: Форма для множественного числа (5+).
            :return: Правильная форма слова.
            """
            n = abs(n) % 100
            n1 = n % 10
            if 10 < n < 20:
                return plural
            if 1 < n1 < 5:
                return dual
            if n1 == 1:
                return singular
            return plural    

        if not isinstance(start_time, datetime) or not isinstance(end_time, datetime):
            raise ValueError("Оба аргумента должны быть объектами datetime.")
        
        if end_time < start_time:
            raise ValueError("Конечное время должно быть позже начального.")
        
        delta = end_time - start_time
        seconds = int(delta.total_seconds())
        
        # Определяем периоды времени
        periods = [
            ('год', 'года', 'лет', 365 * 24 * 60 * 60),
            ('месяц', 'месяца', 'месяцев', 30 * 24 * 60 * 60),
            ('день', 'дня', 'дней', 24 * 60 * 60),
            ('час', 'часа', 'часов', 60 * 60),
            ('минута', 'минуты', 'минут', 60),
            ('секунда', 'секунды', 'секунд', 1)
        ]
        
        parts = []
        for singular, dual, plural, period_seconds in periods:
            if seconds >= period_seconds:
                period_value, seconds = divmod(seconds, period_seconds)
                parts.append(f"{period_value} {get_plural_form(period_value, singular, dual, plural)}")
        
        return ", ".join(parts) if parts else "0 секунд"

    def submit_exam(self, e):
        if not self.save_answer():
            show_snackbar(self.page, "Пожалуйста, ответьте на все вопросы перед отправкой.")
            return
        
        try:
            submitted_at = datetime.now()

            # Преобразуем ответы в правильный формат
            formatted_answers = {}
            for question in self.shuffled_questions:
                question_id = question['id']
                formatted_answers[question_id] = [
                    str(answer['id'])  # Преобразуем ID ответа в строку
                    for answer in question['answers'] 
                    if str(answer['id']) in self.user_answers.get(str(question_id), [])
                ]
            
            startedat = self.started_at.isoformat()
            submittedat = submitted_at.isoformat()
            
            response = requests.post(
                f"{settings.API_ENDPOINTS_URL}{self.exam_id}/submit/",
                json={
                    "user_name": self.user_name,  # Добавляем имя
                    "answers": formatted_answers,
                    "started_at": startedat, # Время начала
                    "submitted_at": submittedat, # Время окончания                    
                }
            )
            
            loger.info(f"response: {response}")
            print(response)

            if response.status_code == 200:
                result = response.json()
                result['time_taken'] = self.format_timedelta(self.started_at, submitted_at)
                self.page.views.pop()
                self.page.views.append(
                    ft.View(
                        route="/result",
                        controls=[
                            ft.AppBar(
                                title=ft.Text("Результат экзамена"),
                                automatically_imply_leading=False,
                                ),
                            ExamResult(page=self.page, result_data=result)
                        ]
                    )
                )
                self.page.update()
            else:
                error_msg = response.json().get("detail", "Произошла ошибка при отправке")
                show_snackbar(self.page, error_msg)
                
        except Exception as e:
            show_snackbar(self.page, f"Ошибка соединения: {str(e)}")


class ExamResult(ft.Container):
    def __init__(self, page: ft.Page, result_data, **kwargs):
        super().__init__(
            padding=20,
            alignment=ft.alignment.center,
            bgcolor=ft.Colors.BLUE,
            border_radius=ft.border_radius.all(30),
            expand=True,
            **kwargs
        )
        self.page = page
        
        # Получаем данные экзамена для проходного балла
        time_limit = result_data.get('time_limit')
        time_taken = result_data.get('time_taken')
        passing_score = result_data.get('passing_score', 70)
        score = result_data['score']
        
        is_time_exceeded = False
        if time_limit:
            time_taken_minutes = self.parse_time_taken(time_taken)
            if time_taken_minutes > time_limit:
                is_time_exceeded = True

        # Определяем цвет и сообщение в зависимости от результата
        result_color = ft.Colors.GREEN if score >= passing_score and not is_time_exceeded else ft.Colors.RED
        result_message = "Экзамен пройден!" if score >= passing_score and not is_time_exceeded else "Экзамен не пройден"

        # Если время превышено, добавляем сообщение
        if is_time_exceeded:
            result_data["is_passed"] = False
            result_message += " (Превышено время выполнения)"

        # Создаем круговой индикатор результата
        progress_ring = ft.ProgressRing(
            value=score / 100,
            width=200,
            height=200,
            stroke_width=20,
            color=result_color,
        )

        # Создаем содержимое контейнера
        self.content = ft.Column(
            controls=[
                ft.Text(
                    "Результаты экзамена",
                    size=32,
                    weight=ft.FontWeight.BOLD,
                    color=ft.Colors.WHITE,
                    width=600,
                ),
                ft.Container(
                    content=progress_ring,
                    margin=ft.margin.symmetric(vertical=20),
                ),
                ft.Text(
                    f"{score}%",
                    size=48,
                    weight=ft.FontWeight.BOLD,
                    color=result_color,
                ),
                ft.Text(
                    result_message,
                    size=24,
                    color=result_color,
                    weight=ft.FontWeight.BOLD,
                ),
                ft.Container(
                    content=ft.Column(
                        controls=[
                            ft.Text(
                                f"Правильных ответов: {result_data.get('correct_answers', 0)}",
                                color=ft.Colors.WHITE,
                            ),
                            ft.Text(
                                f"Всего вопросов: {result_data.get('total_questions', 0)}",
                                color=ft.Colors.WHITE,
                            ),
                            ft.Text(
                                f"Время прохождения: {time_taken}",
                                color=ft.Colors.WHITE,
                            ),
                            ft.Text(
                                f"Проходной балл: {passing_score}%",
                                color=ft.Colors.WHITE,
                            ),
                            ft.Text(
                                "Неправильные ответы:",
                                size=20,
                                color=ft.Colors.WHITE,
                                weight=ft.FontWeight.BOLD,
                            ),
                            ft.Column(
                                controls=[
                                    ft.Text(
                                        f"Вопрос: {incorrect['question_text']}\nВаш ответ: {incorrect['user_answer']}\nПравильный ответ: {incorrect['correct_answer']}",
                                        color=ft.Colors.WHITE,
                                    ) for incorrect in result_data.get('incorrect_answers', [])
                                ],
                                spacing=10,
                            ),                            
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    margin=ft.margin.only(top=20),
                ),
                ft.ElevatedButton(
                    "Вернуться к списку экзаменов",
                    on_click=self.return_to_list,
                    style=ft.ButtonStyle(
                        color=ft.Colors.WHITE,
                        bgcolor=ft.Colors.BLUE_700,
                    ),
                    width=250,
                ),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            scroll=ft.ScrollMode.ADAPTIVE,
            spacing=10,
        )

        self.content.controls.insert(1, ft.Text(
                    f"Пользователь: {result_data['user_name']}",
                    size=24,
                    color=ft.Colors.WHITE
                ))        

    def return_to_list(self, e):
        # Заменяем текущий View вместо очистки
        self.page.views[-1] = ft.View(
            route="/",
            controls=[
                ft.AppBar(
                    title=ft.Text("Список экзаменов"),
                    automatically_imply_leading=False,
                    ),
                
                ExamList(page=self.page)  # Передаем page
            ]
        )
        print(f"Page after replace: {self.page}")
        self.page.update()

    def parse_time_taken(self, time_taken: str) -> float:
        """
        Преобразует строку времени выполнения (например, "2 часа, 15 минут") в минуты.
        """
        if not time_taken:
            return 0

        # Пример: "2 часа, 15 минут" -> 135 минут
        hours = 0
        minutes = 0

        if "час" in time_taken:
            hours = int(time_taken.split("час")[0].strip())
        if "минут" in time_taken:
            minutes = int(time_taken.split("минут")[0].split()[-1].strip())

        return hours * 60 + minutes
    