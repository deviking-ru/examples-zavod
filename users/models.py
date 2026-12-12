from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    interface = models.ManyToManyField('Interface', verbose_name='Интерфейс', help_text='Выберите интерфейс', )
    telega_username = models.CharField(max_length=50, null=True, blank=True, verbose_name='Имя пользователя в Telegram',)
    telega_id_user = models.CharField(max_length=30, verbose_name='ID пользователя',)
    telega_photo_url = models.URLField(max_length=255, null=True, blank=True, verbose_name='Ава из Telegrama',)
    telega_hash = models.CharField(max_length=255, null=True, blank=True, verbose_name='hash телеграмной сессии',)
    is_member = models.BooleanField(blank=False, null=False, default=False, verbose_name="Сотрудник Grand Line")
    Komment_user = models.TextField(blank=True, null=True, verbose_name='Комментарии', )
    created = models.DateTimeField(auto_now_add=True, verbose_name='Создано', )
    updated = models.DateTimeField(auto_now=True, verbose_name='Изменено', )
    

class Interface(models.Model):
    title = models.CharField(max_length=50, verbose_name='Интерфейс', )
    created = models.DateTimeField(auto_now_add=True, verbose_name='Создано', )
    updated = models.DateTimeField(auto_now=True, verbose_name='Изменено', )
    
    def __str__(self):
        return self.title
    
    class Meta:
        verbose_name = 'Интерфейс'
        verbose_name_plural = 'Интерфейсы'
        ordering = ['title']
    