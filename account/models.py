from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
# Create your models here.

class User(AbstractUser):
    ROLE_CHOICES = [
        ('teacher', 'Учитель'),
        ('student', 'Студент'),
        ('manager', 'Менеджер'),
        ('admin', 'Админ'),
        ('assistent', 'Ассистент'),
    ]
    username = models.CharField(max_length=125, blank=True, verbose_name='Псевдоним')
    first_name= models.CharField(max_length=125, blank=True, null=True, verbose_name='Имя')
    last_name= models.CharField(max_length=125, blank=True, null=True, verbose_name='Фамилия')
    email = models.EmailField(unique=True, verbose_name='Почта')
    role = models.CharField(max_length=128, choices=ROLE_CHOICES, default='student', blank=True, null=True, verbose_name='Роль пользователя')
    date_joined = models.DateTimeField(auto_now_add=True, verbose_name='Дата регистрации', blank=True, null=True)

    USERNAME_FIELD='email'
    REQUIRED_FIELDS = [ 'username', 'first_name', ]

    def generate_unique_username(self):
        email_prefix = self.email.split('@')[0] if self.email else 'user'
        first_name_part = self.first_name.lower() if self.first_name else 'user'
        base_username = f"{first_name_part}_{email_prefix.lower()}"
        username = base_username
        counter = 1

        while User.objects.filter(username=username).exclude(pk=self.pk).exists():
            username = f"{base_username}_{counter}"
            counter += 1

        return username

    def save(self, *args, **kwargs):
        if not self.username:
            self.username = self.generate_unique_username()
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.username} : {self.email}'