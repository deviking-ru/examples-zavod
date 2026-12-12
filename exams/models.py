from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from django.utils.translation import ngettext


class Exam(models.Model):
    name = models.CharField(max_length=255, verbose_name="Наименование экзамена")
    description = models.TextField(blank=True, null=True, verbose_name="Описание экзамена")
    passing_score = models.FloatField(
        default=70.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(100.0)],
        verbose_name="Проходной балл (%)"
    )
    time_limit = models.IntegerField(
        default=0,
        verbose_name="Ограничение по времени (минуты)",
        help_text="Оставьте пустым, если нет ограничения"
    )
    is_active = models.BooleanField(default=True, verbose_name="Активен")
    created_at = models.DateTimeField(default=timezone.now, blank=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(default=timezone.now, blank=True, verbose_name="Дата изменения")

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Экзамен"
        verbose_name_plural = "Экзамены"
        ordering = ['-created_at']

class Question(models.Model):
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name='questions', verbose_name="Экзамен")
    text = models.TextField(verbose_name="Текст вопроса")
    # text = models.TextField(blank=True, null=True, verbose_name="Текст ответа")
    points = models.FloatField(
        default=1.0,
        validators=[MinValueValidator(0.1)],
        verbose_name="Баллы за вопрос"
    )
    created_at = models.DateTimeField(default=timezone.now, blank=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(default=timezone.now, blank=True, verbose_name="Дата изменения")

    def __str__(self):
        return f"{self.exam.name} - {self.text[:50]}..."

    class Meta:
        verbose_name = "Вопрос"
        verbose_name_plural = "Вопросы"
        ordering = ['exam']

class Answer(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='answers', verbose_name="Вопрос")
    # text = models.CharField(max_length=255, verbose_name="Текст ответа")
    text = models.TextField(blank=True, null=True, verbose_name="Текст ответа")
    is_correct = models.BooleanField(default=False, verbose_name="Правильный ответ")
    # explanation = models.TextField(
    #     blank=True, 
    #     null=True, 
    #     verbose_name="Объяснение ответа",
    #     help_text="Объясните, почему этот ответ правильный или неправильный"
    # )
    created_at = models.DateTimeField(default=timezone.now, blank=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(default=timezone.now, blank=True, verbose_name="Дата изменения")

    def __str__(self):
        return f"{self.question.text[:30]} - {self.text[:30]}"

    class Meta:
        verbose_name = "Ответ"
        verbose_name_plural = "Ответы"

class ExamResult(models.Model):
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name='results', verbose_name='Экзамен')
    user_name = models.CharField(max_length=255, blank=False, default=None, verbose_name="Имя экзаменуемого")
    score = models.FloatField(default=0.0, verbose_name="Итоговый балл")
    correct_answers = models.IntegerField(verbose_name="Правильные ответы")
    total_questions = models.IntegerField(verbose_name="Всего вопросов")
    is_passed = models.BooleanField(null=True, blank=True, verbose_name="Сдан")
    started_at = models.DateTimeField(auto_now_add=True, blank=True, verbose_name="Время начала")
    submitted_at = models.DateTimeField(auto_now_add=True, blank=True, verbose_name="Время завершения")
    incorrect_answers = models.JSONField(
    default=list,
    verbose_name="Неправильные ответы",
    help_text="Структура: [{'question': текст, 'user_answers': [], 'correct_answers': []}]",
    null=True,  # Разрешаем NULL в базе
    blank=True,  # Разрешаем пустое значение в формах    
)

    def get_incorrect_display(self):
        """Форматированный вывод для админки"""
        result = []
        for idx, item in enumerate(self.incorrect_answers, 1):
            result.append(
                f"{idx}. Вопрос: {item.get('question_text', '')}\n"
                f"   Ваши ответы: {', '.join(item.get('user_answer', []))}\n"
                f"   Правильные ответы: {', '.join(item.get('correct_answer', []))}"
            )
        return "\n\n".join(result)

    get_incorrect_display.short_description = "Неправильные ответы"

    @property
    def passed_status_display(self):
        return "Сдал" if self.is_passed else "Не сдал"
    
    def duration(self):
        """Расчет длительности между start_time и end_time"""
        if not self.submitted_at or not self.started_at:
            return "Н/Д"
            
        delta = self.submitted_at - self.started_at
        
        if delta.total_seconds() < 0:
            return "Ошибка: конец раньше начала"
            
        seconds = int(delta.total_seconds())
        periods = [
            ('день', 'дня', 'дней', 86400),
            ('час', 'часа', 'часов', 3600),
            ('минута', 'минуты', 'минут', 60),
            ('секунда', 'секунды', 'секунд', 1)
        ]
        
        parts = []
        for singular, dual, plural, period_seconds in periods:
            if seconds >= period_seconds:
                period_value, seconds = divmod(seconds, period_seconds)
                parts.append(self.format_period(period_value, singular, dual, plural))
        
        return ", ".join(parts) if parts else "0 секунд"

    def format_period(self, value, singular, dual, plural):
        return ngettext(
            '%(num)d %(type)s',
            '%(num)d %(type)s',
            value
        ) % {'num': value, 'type': self.get_plural_form(value, singular, dual, plural)}
    
    @staticmethod
    def get_plural_form(n, singular, dual, plural):
        n = abs(n) % 100
        n1 = n % 10
        if 10 < n < 20:
            return plural
        if 1 < n1 < 5:
            return dual
        if n1 == 1:
            return singular
        return plural

    duration.short_description = "Затраченное время"        

    def __str__(self):
        return f"{self.exam.name} - Балл: {self.score}%"

    class Meta:
        verbose_name = "Результат экзамена"
        verbose_name_plural = "Результаты экзаменов"
        ordering = ['-submitted_at']


class UserAnswer(models.Model):
    result = models.ForeignKey(ExamResult, on_delete=models.CASCADE, related_name='user_answers', verbose_name="Результат")
    question = models.ForeignKey(Question, on_delete=models.CASCADE, verbose_name="Вопрос")
    selected_answer = models.ForeignKey(Answer, on_delete=models.CASCADE, verbose_name="Ответы пользователя")    
    # answer_text = models.CharField(max_length=255, verbose_name="Ответ пользователя")
    answer_text = models.TextField(blank=True, null=True, verbose_name="Ответ пользователя")
    is_correct = models.BooleanField(default=False, verbose_name="Правильно")
    created_at = models.DateTimeField(default=timezone.now, blank=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(default=timezone.now, blank=True, verbose_name="Дата изменения")

    def __str__(self):
        return f"{self.question.text[:30]} - {self.answer_text[:30]}"

    class Meta:
        verbose_name = "Ответ пользователя"
        verbose_name_plural = "Ответы пользователей"
        
        
