import random
import string

from django.db import models
from account.models import User
from django.utils import timezone
# Create your models here.
STATUS_CHOICES = [
        ('new', 'Новое'),
        ('checking', 'Проверяется'),
        ('checked', 'Проверено'),
    ]

STUDENT_STATUS_CHOICES = [
    ('registred', 'Зарегистрировался'),
    ('starts study', 'Начал обучени'),
    ('rejected', 'Бросил'),
    ('completed', 'Завершил'),
]

class Course(models.Model):
    title = models.CharField(max_length=128, verbose_name='Название курса')
    description = models.TextField(verbose_name='Описание курса')
    teacher = models.ForeignKey(User, on_delete=models.SET(1), verbose_name='Преподаватель')
    created_at = models.DateField(auto_now_add=True, verbose_name='Дата создания')
    logo = models.ImageField(upload_to='course_logos', blank=True, null=True, verbose_name='Лого курса')
    class Meta:
        verbose_name = 'Курс'
        verbose_name_plural = 'Курсы'
    def __str__(self):
        return f'{self.title} - {self.teacher}'


def generate_invite_code(length=10):
    chars = string.ascii_uppercase + string.digits
    return ''.join(random.choices(chars, k=length))
 
class Group(models.Model):
    title = models.CharField(max_length=128, verbose_name='Название группы')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, verbose_name='Курс')
    created_at = models.DateField(auto_now_add=True, verbose_name='Дата создания группы')
    assistent = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Ассистент')
    is_finished = models.BooleanField(default=False, verbose_name='Обучение завершено')
    finish_date = models.DateField(blank=True, null=True, verbose_name='Дата окончания')
    invite_code = models.CharField(max_length=10, blank=True, null=True, unique=True, verbose_name='Код присоединения')
    
    def save(self, *args, **kwargs):
        if not self.invite_code:
            while True:
                code = generate_invite_code()
                if not Group.objects.filter(invite_code=code).exists():
                    self.invite_code = code
                    break
        super().save(*args, **kwargs)

    class Meta:
        verbose_name = 'Группа'
        verbose_name_plural = 'Группы'

    def __str__(self):
        return f'{self.title} - {self.created_at}'
    
class Enrollment(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='Студент')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, verbose_name='Курс')
    group = models.ForeignKey(Group, on_delete=models.CASCADE, verbose_name='Группа')
    enrolled_at = models.DateField(auto_now_add=True, verbose_name='Дата добавления к группе')
    status = models.CharField(max_length=128, choices=STUDENT_STATUS_CHOICES, default='registred', verbose_name='Статус ученика в группе')
    class Meta:
        verbose_name = 'Зачисление'
        verbose_name_plural = 'Зачисления'

    def __str__(self):
        return f'{self.student}: {self.course} - {self.group}'

class Assigment(models.Model):
    enrollment = models.ForeignKey(Enrollment, on_delete=models.CASCADE, verbose_name='Группа и курс')
    title = models.CharField(max_length=255, verbose_name='Название Задания')
    topic = models.CharField(max_length=128, verbose_name='Тема урока')
    description = models.TextField(verbose_name='Описание задания')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    deadline = models.DateTimeField(blank=True, null=True, verbose_name='Срок сдачи')
    max_points = models.IntegerField(blank=True, null=True, verbose_name='Максимальная оценка')
    file = models.FileField(upload_to='assigment_files', blank=True, null=True, verbose_name='Файл с заданием')
    class Meta:
        verbose_name = 'Задание'
        verbose_name_plural = 'Задания'

    def __str__(self):
        return f'{self.topic} : {self.title} - {self.deadline}'
    
class Submission(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='Студент')
    assigment = models.ForeignKey(Assigment, on_delete=models.CASCADE, verbose_name='Задание')
    version = models.CharField(max_length=128, blank=True, null=True, verbose_name='Версия')
    status = models.CharField(max_length=128, choices=STATUS_CHOICES, default='new', verbose_name='Статус')
    student_comment = models.TextField(verbose_name='Комментарий студента')
    submitted_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата сдачи решения')

    def generate_version(self):
        count = Submission.objects.filter(
            student=self.student,
            assigment=self.assigment
        ).count()

        return f'v{count + 1}'

    def save(self, *args, **kwargs):
        if not self.version:
            self.version = self.generate_version()
        super().save(*args, **kwargs)
    class Meta:
        verbose_name = 'Решение студента'
        verbose_name_plural = 'Решения студентов'

    def __str__(self):
        return f'{self.assigment} ({self.status}): {self.student} - {self.submitted_at}'
    
class SubmittedFile(models.Model):
    submission = models.ForeignKey(Submission, on_delete=models.CASCADE, verbose_name='Решение')
    file = models.FileField(upload_to='submissions', verbose_name='Файл решения')
    original_name = models.CharField(max_length=255, blank=True, null=True, verbose_name='Название файла')
    uploaded_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата загрузки')

    def save(self, *args, **kwargs):
        name = self.file.name.split('/')[-1].split('.')
        name.pop()
        name = '_'.join(name)
        self.original_name = name
        super().save(*args, **kwargs)

    class Meta:
        verbose_name = 'Сданный файл'
        verbose_name_plural = 'Сданные файлы'

    def __str__(self):
        return f'{self.submission}: {self.original_name} - {self.uploaded_at}'
    
class Feedback(models.Model):
    submission = models.ForeignKey(Submission, on_delete=models.CASCADE, verbose_name='Решение')
    teacher = models.ForeignKey(User, on_delete=models.SET(1), verbose_name='Преподаватель')
    comment = models.TextField(verbose_name='Комментарий к работе')
    points = models.IntegerField(blank=True, null=True, verbose_name='Оценка')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    status_after_review = models.CharField(max_length=128, choices=STATUS_CHOICES, default='checked')

    class Meta:
        verbose_name = 'Отзыв преподавателя'
        verbose_name_plural = 'Отзывы преподавателей'

    def __str__(self):
        return f'{self.submission}: {self.teacher} - {self.points} ({self.created_at})'

class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='Пользователь')
    text = models.TextField(verbose_name='Информация уведомления')
    link = models.CharField(max_length=128, blank=True, null=True, verbose_name='Ссылка на место уведомления (По необходимости)')
    is_read = models.BooleanField(default=False, verbose_name='Прочитано?')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')

    class Meta:
        verbose_name = 'Уведомление'
        verbose_name_plural = 'Уведомления'

    def __str__(self):
        return f'{self.user} : {self.is_read} ({self.created_at})'