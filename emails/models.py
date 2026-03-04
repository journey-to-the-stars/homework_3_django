from django.db import models
from django.contrib.auth.models import User

class Email(models.Model):
    FOLDER_CHOICES = [
        ('inbox', 'Входящие'),
        ('sent', 'Отправленные'),
        ('archive', 'Архив'),
        ('trash', 'Корзина'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='emails', verbose_name='Владелец')
    from_email = models.EmailField(verbose_name='Отправитель')
    to_email = models.EmailField(verbose_name='Получатель')
    subject = models.CharField(max_length=255, verbose_name='Тема')
    body = models.TextField(verbose_name='Текст письма')
    sent_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата отправки')
    folder = models.CharField(max_length=10, choices=FOLDER_CHOICES, default='inbox', verbose_name='Папка')
    is_read = models.BooleanField(default=False, verbose_name='Прочитано')

    class Meta:
        ordering = ['-sent_at']
        verbose_name = 'Письмо'
        verbose_name_plural = 'Письма'

    def __str__(self):
        return f'{self.subject} - {self.from_email} -> {self.to_email} ({self.user.username})'