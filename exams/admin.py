# from django.urls import path
# from django.shortcuts import render
# from django.contrib import admin, messages
# from django.utils.html import format_html
# from .models import Exam, Question, Answer, ExamResult
# from config.custom_admin import custom_admin_site
# from django.http import HttpResponseRedirect, HttpResponse
# from django.urls import reverse
# import pandas as pd
# from .forms import ImportExamsForm
# from io import BytesIO
# from django.db import transaction
# import logging

# loger = logging.getLogger('main')


# class PassedStatusFilter(admin.SimpleListFilter):
#     title = 'Статус сдачи'
#     parameter_name = 'passed_status'

#     def lookups(self, request, model_admin):
#         return (
#             ('passed', 'Сдал'),
#             ('not_passed', 'Не сдал'),
#         )

#     def queryset(self, request, queryset):
#         if self.value() == 'passed':
#             return queryset.filter(is_passed=True)
#         if self.value() == 'not_passed':
#             return queryset.filter(is_passed=False)

# class AnswerInline(admin.TabularInline):
#     model = Answer
#     extra = 4
#     fields = ('text', 'is_correct')

# class QuestionInline(admin.StackedInline):
#     model = Question
#     extra = 1
#     fields = ('text', 'points')
#     show_change_link = True


# @admin.register(Exam, site=custom_admin_site)
# class ExamAdmin(admin.ModelAdmin):
#     list_display = ('name', 'passing_score', 'time_limit', 'is_active', 'question_count', 'created_at')
#     list_filter = ('is_active', 'created_at')
#     search_fields = ('name', 'description')
#     inlines = [QuestionInline]
#     change_list_template = 'admin/exams/exam/change_list.html'    
#     actions = ['export_selected_exams']  # Добавляем действие для экспорта

#     def question_count(self, obj):
#         return obj.questions.count()
#     question_count.short_description = "Количество вопросов"

#     def get_urls(self):
#         urls = super().get_urls()
#         custom_urls = [
#             path('import-excel/', self.import_excel, name='import_excel'),
#             path('export-excel/', self.export_excel, name='export_excel'),
#         ]
#         return custom_urls + urls


#     def import_excel(self, request):
#         if request.method == 'POST':
#             form = ImportExamsForm(request.POST, request.FILES)
#             if form.is_valid():
#                 file = request.FILES['file']
#                 try:
#                     with transaction.atomic():  # Начинаем транзакцию
#                         df = pd.read_excel(file)
#                         loger.info("Файл успешно прочитан")

#                         # Проверка наличия необходимых столбцов
#                         required_columns = ['Название экзамена', 'Вопрос', 'Ответы', 'Правильный ответ']
#                         if not all(column in df.columns for column in required_columns):
#                             raise ValueError("Файл должен содержать столбцы: Название экзамена, Вопрос, Ответы, Правильный ответ")

#                         # Группируем данные по экзаменам
#                         exams = df.groupby('Название экзамена')

#                         for exam_name, exam_data in exams:
#                             self.message_user(request, f"Обработка экзамена: {exam_name}", messages.SUCCESS)

#                             # Создаем экзамен
#                             exam, created = Exam.objects.get_or_create(
#                                 name=exam_name,
#                                 defaults={
#                                     'description': f"Импортированный экзамен: {exam_name}",
#                                     'passing_score': 70.0,
#                                     'is_active': True
#                                 }
#                             )
#                             loger.info(f"Экзамен создан/найден: {exam.name}")

#                             # Добавляем вопросы и ответы
#                             for _, row in exam_data.iterrows():
#                                 question_text = row['Вопрос']
#                                 answers = row['Ответы'].split(';')  # Ответы разделены точкой с запятой

#                                 # Проверка правильных ответов
#                                 try:
#                                     correct_answers = [int(x) - 1 for x in row['Правильный ответ'].split(',')]  # Преобразуем индексы (начинаются с 1)
#                                 except (ValueError, AttributeError):
#                                     raise ValueError(f"Некорректный формат правильных ответов: {row['Правильный ответ']}")

#                                 loger.info(f"Обработка вопроса: {question_text}")
#                                 loger.info(f"Ответы: {answers}")
#                                 loger.info(f"Правильные ответы: {correct_answers}")

#                                 # Создаем вопрос
#                                 question = Question.objects.create(
#                                     exam=exam,
#                                     text=question_text
#                                 )
#                                 loger.info(f"Вопрос создан: {question.text}")

#                                 # Создаем ответы
#                                 for i, answer_text in enumerate(answers):
#                                     is_correct = i in correct_answers  # Проверяем, является ли ответ правильным
#                                     Answer.objects.create(
#                                         question=question,
#                                         text=answer_text.strip(),
#                                         is_correct=is_correct
#                                     )
#                                     loger.info(f"Ответ создан: {answer_text.strip()} (правильный: {is_correct})")

#                         self.message_user(request, "Данные успешно импортированы", messages.SUCCESS)
#                         return HttpResponseRedirect(reverse('admin:exams_exam_changelist'))

#                 except Exception as e:
#                     self.message_user(request, f"Ошибка при импорте: {str(e)}", messages.ERROR)
#             else:
#                 loger.info()
#                 self.message_user(request, f"Форма невалидна: {form.errors}", messages.ERROR)
#         else:
#             form = ImportExamsForm()

#         context = {
#             'form': form,
#             'opts': self.model._meta,
#             'title': 'Импорт экзаменов из Excel',
#         }
#         return render(request, 'admin/exams/import_excel.html', context)

#     def export_excel(self, request):
#         try:
#             # Создаем DataFrame для экспорта
#             data = []

#             # Получаем все экзамены
#             exams = Exam.objects.all()

#             for exam in exams:
#                 # Получаем все вопросы для экзамена
#                 questions = exam.questions.all()

#                 for question in questions:
#                     # Получаем все ответы для вопроса
#                     answers = question.answers.all()
#                     correct_answers = []

#                     # Формируем строку с ответами и находим индексы правильных ответов
#                     answer_texts = []
#                     for i, answer in enumerate(answers):
#                         answer_texts.append(answer.text)
#                         if answer.is_correct:
#                             correct_answers.append(str(i + 1))  # Добавляем 1 к индексу

#                     # Добавляем строку в данные
#                     data.append({
#                         'Название экзамена': exam.name,
#                         'Вопрос': question.text,
#                         'Ответы': '; '.join(answer_texts),
#                         'Правильный ответ': ','.join(correct_answers)  # Правильные ответы через запятую (начинаются с 1)
#                     })

#             # Создаем DataFrame
#             df = pd.DataFrame(data)

#             # Сохраняем DataFrame в BytesIO
#             output = BytesIO()
#             with pd.ExcelWriter(output, engine='openpyxl') as writer:
#                 df.to_excel(writer, index=False, sheet_name='Экзамены')
#             output.seek(0)

#             # Возвращаем файл как HTTP-ответ
#             response = HttpResponse(output, content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
#             response['Content-Disposition'] = 'attachment; filename=exams_export.xlsx'
#             return response

#         except Exception as e:
#             loger.info(f"Ошибка при экспорте: {str(e)}")
#             return HttpResponseRedirect(reverse('admin:exams_exam_changelist'))

#     def export_selected_exams(self, request, queryset):
#         """Действие для экспорта выбранных экзаменов"""
#         try:
#             # Создаем DataFrame для экспорта
#             data = []

#             # Перебираем выбранные экзамены
#             for exam in queryset:
#                 # Получаем все вопросы для экзамена
#                 questions = exam.questions.all()

#                 for question in questions:
#                     # Получаем все ответы для вопроса
#                     answers = question.answers.all()
#                     correct_answers = []

#                     # Формируем строку с ответами и находим индексы правильных ответов
#                     answer_texts = []
#                     for i, answer in enumerate(answers):
#                         answer_texts.append(answer.text)
#                         if answer.is_correct:
#                             correct_answers.append(str(i + 1))  # Добавляем 1 к индексу

#                     # Добавляем строку в данные
#                     data.append({
#                         'Название экзамена': exam.name,
#                         'Вопрос': question.text,
#                         'Ответы': '; '.join(answer_texts),
#                         'Правильный ответ': ','.join(correct_answers)  # Правильные ответы через запятую (начинаются с 1)
#                     })

#             # Создаем DataFrame
#             df = pd.DataFrame(data)

#             # Сохраняем DataFrame в BytesIO
#             output = BytesIO()
#             with pd.ExcelWriter(output, engine='openpyxl') as writer:
#                 df.to_excel(writer, index=False, sheet_name='Экзамены')
#             output.seek(0)

#             # Возвращаем файл как HTTP-ответ
#             response = HttpResponse(output, content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
#             response['Content-Disposition'] = 'attachment; filename=selected_exams_export.xlsx'
#             return response

#         except Exception as e:
#             self.message_user(request, f"Ошибка при экспорте: {str(e)}", messages.ERROR)
#             return HttpResponseRedirect(reverse('admin:exams_exam_changelist'))

#     export_selected_exams.short_description = "Экспорт выбранных экзаменов в Excel"


# @admin.register(Question, site=custom_admin_site)
# class QuestionAdmin(admin.ModelAdmin):
#     list_display = ('exam', 'text_preview', 'points', 'answer_count')
#     list_filter = ('exam', 'created_at')
#     search_fields = ('text', 'exam__name')
#     inlines = [AnswerInline]

#     def text_preview(self, obj):
#         return obj.text[:100] + "..." if len(obj.text) > 100 else obj.text
#     text_preview.short_description = "Текст вопроса"

#     def answer_count(self, obj):
#         return obj.answers.count()
#     answer_count.short_description = "Количество ответов"

# @admin.register(Answer, site=custom_admin_site)
# class AnswerAdmin(admin.ModelAdmin):
#     list_display = ('question_id', 'text', 'is_correct')
#     list_filter = ('is_correct', 'question__exam')
#     search_fields = ('text', 'question__text')

# @admin.register(ExamResult, site=custom_admin_site)
# class ExamResultAdmin(admin.ModelAdmin):
#         # Убираем поле из всех разделов
#     exclude = ('incorrect_answers',) 
#     list_display = ('user_name', 
#                     'passed_status', 
#                     'exam', 
#                     'score',
#                     'total_questions',  
#                     'correct_answers',
#                     # 'formatted_incorrect', 
#                     'duration', 
#                     'submitted_at')
#     list_filter = (PassedStatusFilter, 'exam', 'submitted_at')
#     readonly_fields = ('passed_status', 
#                     'score',  
#                     'total_questions', 
#                     'correct_answers', 
#                     'get_incorrect_display', 
#                     'duration', 
#                     'started_at', 
#                     'submitted_at')

#     def passed_status(self, obj):
#         color = 'green' if obj.is_passed else 'red'
#         return format_html(
#             '<span style="color: {};">{}</span>',
#             color,
#             "Сдал" if obj.is_passed else "Не сдал"
#         )

#     passed_status.short_description = 'Статус'

#     def formatted_incorrect(self, obj):
#         return format_html(
#             "<pre style='white-space: pre-wrap'>{}</pre>", 
#             obj.get_incorrect_display()
#     )

#     formatted_incorrect.short_description = "Неправильные ответы"
#     ordering = ('-submitted_at',)


from django.urls import path
from django.shortcuts import render
from django.contrib import admin, messages
from django.utils.html import format_html
from .models import Exam, Question, Answer, ExamResult
from config.custom_admin import custom_admin_site
from django.http import HttpResponseRedirect, HttpResponse
from django.urls import reverse
import pandas as pd
from .forms import ImportExamsForm
from io import BytesIO
from django.db import transaction
import logging

logger = logging.getLogger('main')


class PassedStatusFilter(admin.SimpleListFilter):
    title = 'Статус сдачи'
    parameter_name = 'passed_status'

    def lookups(self, request, model_admin):
        return (
            ('passed', 'Сдал'),
            ('not_passed', 'Не сдал'),
        )

    def queryset(self, request, queryset):
        if self.value() == 'passed':
            return queryset.filter(is_passed=True)
        if self.value() == 'not_passed':
            return queryset.filter(is_passed=False)


class AnswerInline(admin.TabularInline):
    model = Answer
    extra = 4
    fields = ('text', 'is_correct')


class QuestionInline(admin.StackedInline):
    model = Question
    extra = 1
    fields = ('text', 'points')
    show_change_link = True  # Позволяет переходить к редактированию вопроса


@admin.register(Exam, site=custom_admin_site)
class ExamAdmin(admin.ModelAdmin):
    list_display = ('name', 'passing_score', 'time_limit', 'is_active', 'question_count', 'created_at', 'view_questions_link')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'description')
    inlines = [QuestionInline]  # Вложенные вопросы
    change_list_template = 'admin/exams/exam/change_list.html'
    actions = ['export_selected_exams']

    def question_count(self, obj):
        return obj.questions.count()
    question_count.short_description = "Количество вопросов"

    def view_questions_link(self, obj):
        """Ссылка на список вопросов для экзамена."""
        count = obj.questions.count()
        if count > 0:
            url = reverse('admin:exams_question_changelist') + f'?exam__id__exact={obj.id}'
            return format_html('<a href="{}">Перейти к вопросам ({})</a>', url, count)
        return "Нет вопросов"
    view_questions_link.short_description = "Вопросы"

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('import-excel/', self.import_excel, name='import_excel'),
            path('export-excel/', self.export_excel, name='export_excel'),
        ]
        return custom_urls + urls

    def import_excel(self, request):
        if request.method == 'POST':
            form = ImportExamsForm(request.POST, request.FILES)
            if form.is_valid():
                file = request.FILES['file']
                try:
                    with transaction.atomic():  # Начинаем транзакцию
                        df = pd.read_excel(file)
                        logger.info("Файл успешно прочитан")

                        # Проверка наличия необходимых столбцов
                        required_columns = ['Название экзамена', 'Вопрос', 'Ответы', 'Правильный ответ']
                        if not all(column in df.columns for column in required_columns):
                            raise ValueError("Файл должен содержать столбцы: Название экзамена, Вопрос, Ответы, Правильный ответ")

                        # Группируем данные по экзаменам
                        exams = df.groupby('Название экзамена')

                        for exam_name, exam_data in exams:
                            self.message_user(request, f"Обработка экзамена: {exam_name}", messages.SUCCESS)

                            # Создаем экзамен
                            exam, created = Exam.objects.get_or_create(
                                name=exam_name,
                                defaults={
                                    'description': f"Импортированный экзамен: {exam_name}",
                                    'passing_score': 70.0,
                                    'is_active': True
                                }
                            )
                            logger.info(f"Экзамен создан/найден: {exam.name}")

                            # Добавляем вопросы и ответы
                            for _, row in exam_data.iterrows():
                                question_text = row['Вопрос']
                                answers = row['Ответы'].split(';')  # Ответы разделены точкой с запятой

                                # Проверка правильных ответов
                                try:
                                    correct_answers = [int(x) - 1 for x in row['Правильный ответ'].split(',')]  # Преобразуем индексы (начинаются с 1)
                                except (ValueError, AttributeError):
                                    raise ValueError(f"Некорректный формат правильных ответов: {row['Правильный ответ']}")

                                logger.info(f"Обработка вопроса: {question_text}")
                                logger.info(f"Ответы: {answers}")
                                logger.info(f"Правильные ответы: {correct_answers}")

                                # Создаем вопрос
                                question = Question.objects.create(
                                    exam=exam,
                                    text=question_text
                                )
                                logger.info(f"Вопрос создан: {question.text}")

                                # Создаем ответы
                                for i, answer_text in enumerate(answers):
                                    is_correct = i in correct_answers  # Проверяем, является ли ответ правильным
                                    Answer.objects.create(
                                        question=question,
                                        text=answer_text.strip(),
                                        is_correct=is_correct
                                    )
                                    logger.info(f"Ответ создан: {answer_text.strip()} (правильный: {is_correct})")

                        self.message_user(request, "Данные успешно импортированы", messages.SUCCESS)
                        return HttpResponseRedirect(reverse('admin:exams_exam_changelist'))

                except Exception as e:
                    self.message_user(request, f"Ошибка при импорте: {str(e)}", messages.ERROR)
            else:
                logger.info()
                self.message_user(request, f"Форма невалидна: {form.errors}", messages.ERROR)
        else:
            form = ImportExamsForm()

        context = {
            'form': form,
            'opts': self.model._meta,
            'title': 'Импорт экзаменов из Excel',
        }
        return render(request, 'admin/exams/import_excel.html', context)

    def export_excel(self, request):
        try:
            # Создаем DataFrame для экспорта
            data = []

            # Получаем все экзамены
            exams = Exam.objects.all()

            for exam in exams:
                # Получаем все вопросы для экзамена
                questions = exam.questions.all()

                for question in questions:
                    # Получаем все ответы для вопроса
                    answers = question.answers.all()
                    correct_answers = []

                    # Формируем строку с ответами и находим индексы правильных ответов
                    answer_texts = []
                    for i, answer in enumerate(answers):
                        answer_texts.append(answer.text)
                        if answer.is_correct:
                            correct_answers.append(str(i + 1))  # Добавляем 1 к индексу

                    # Добавляем строку в данные
                    data.append({
                        'Название экзамена': exam.name,
                        'Вопрос': question.text,
                        'Ответы': '; '.join(answer_texts),
                        'Правильный ответ': ','.join(correct_answers)  # Правильные ответы через запятую (начинаются с 1)
                    })

            # Создаем DataFrame
            df = pd.DataFrame(data)

            # Сохраняем DataFrame в BytesIO
            output = BytesIO()
            with pd.ExcelWriter(output, engine='openpyxl') as writer:
                df.to_excel(writer, index=False, sheet_name='Экзамены')
            output.seek(0)

            # Возвращаем файл как HTTP-ответ
            response = HttpResponse(output, content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
            response['Content-Disposition'] = 'attachment; filename=exams_export.xlsx'
            return response

        except Exception as e:
            logger.info(f"Ошибка при экспорте: {str(e)}")
            return HttpResponseRedirect(reverse('admin:exams_exam_changelist'))

    def export_selected_exams(self, request, queryset):
        """Действие для экспорта выбранных экзаменов"""
        try:
            # Создаем DataFrame для экспорта
            data = []

            # Перебираем выбранные экзамены
            for exam in queryset:
                # Получаем все вопросы для экзамена
                questions = exam.questions.all()

                for question in questions:
                    # Получаем все ответы для вопроса
                    answers = question.answers.all()
                    correct_answers = []

                    # Формируем строку с ответами и находим индексы правильных ответов
                    answer_texts = []
                    for i, answer in enumerate(answers):
                        answer_texts.append(answer.text)
                        if answer.is_correct:
                            correct_answers.append(str(i + 1))  # Добавляем 1 к индексу

                    # Добавляем строку в данные
                    data.append({
                        'Название экзамена': exam.name,
                        'Вопрос': question.text,
                        'Ответы': '; '.join(answer_texts),
                        'Правильный ответ': ','.join(correct_answers)  # Правильные ответы через запятую (начинаются с 1)
                    })

            # Создаем DataFrame
            df = pd.DataFrame(data)

            # Сохраняем DataFrame в BytesIO
            output = BytesIO()
            with pd.ExcelWriter(output, engine='openpyxl') as writer:
                df.to_excel(writer, index=False, sheet_name='Экзамены')
            output.seek(0)

            # Возвращаем файл как HTTP-ответ
            response = HttpResponse(output, content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
            response['Content-Disposition'] = 'attachment; filename=selected_exams_export.xlsx'
            return response

        except Exception as e:
            self.message_user(request, f"Ошибка при экспорте: {str(e)}", messages.ERROR)
            return HttpResponseRedirect(reverse('admin:exams_exam_changelist'))

    export_selected_exams.short_description = "Экспорт выбранных экзаменов в Excel"


@admin.register(Question, site=custom_admin_site)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('exam', 'text_preview', 'points', 'answer_count', 'view_answers_link')
    list_filter = ('exam', 'created_at')
    search_fields = ('text', 'exam__name')
    inlines = [AnswerInline]  # Вложенные ответы

    def text_preview(self, obj):
        return obj.text[:100] + "..." if len(obj.text) > 100 else obj.text
    text_preview.short_description = "Текст вопроса"

    def answer_count(self, obj):
        return obj.answers.count()
    answer_count.short_description = "Количество ответов"

    def view_answers_link(self, obj):
        """Ссылка на список ответов для вопроса."""
        count = obj.answers.count()
        if count > 0:
            url = reverse('admin:exams_answer_changelist') + f'?question__id__exact={obj.id}'
            return format_html('<a href="{}">Перейти к ответам ({})</a>', url, count)
        return "Нет ответов"
    view_answers_link.short_description = "Ответы"


@admin.register(Answer, site=custom_admin_site)
class AnswerAdmin(admin.ModelAdmin):
    list_display = ('question', 'text', 'is_correct')
    list_filter = ('is_correct', 'question__exam')
    search_fields = ('text', 'question__text')


@admin.register(ExamResult, site=custom_admin_site)
class ExamResultAdmin(admin.ModelAdmin):
    exclude = ('incorrect_answers',)
    list_display = ('user_name', 'passed_status', 'exam', 'score', 'total_questions', 'correct_answers', 'duration', 'submitted_at')
    list_filter = (PassedStatusFilter, 'exam', 'submitted_at')
    readonly_fields = ('passed_status', 'score', 'total_questions', 'correct_answers', 'get_incorrect_display', 'duration', 'started_at', 'submitted_at')

    def passed_status(self, obj):
        color = 'green' if obj.is_passed else 'red'
        return format_html(
            '<span style="color: {};">{}</span>',
            color,
            "Сдал" if obj.is_passed else "Не сдал"
        )
    passed_status.short_description = 'Статус'

    def formatted_incorrect(self, obj):
        return format_html(
            "<pre style='white-space: pre-wrap'>{}</pre>",
            obj.get_incorrect_display()
        )
    formatted_incorrect.short_description = "Неправильные ответы"
    ordering = ('-submitted_at',)