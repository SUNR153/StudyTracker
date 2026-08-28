from django.contrib import admin
from .models import *
# Register your models here.

# admin.site.register(Course)
# admin.site.register(Group)
# admin.site.register(Enrollment)
# admin.site.register(Assigment)
# admin.site.register(Submission)
# admin.site.register(SubmittedFile)
# admin.site.register(Feedback)
# admin.site.register(Notification)

class TeacherUserFilter(admin.SimpleListFilter):
    title = 'Преподаватели'
    parameter_name = 'teacher_user'

    def lookups(self, request, model_admin):
        teacher_user = User.objects.filter(role='teacher')
        return [
            (user.id, f'{user.first_name} {user.last_name}' if user.first_name else user.username) for user in teacher_user
        ]

    def queryset(self, request, queryset):
        if self.value():
            return queryset.filter(teacher__id = self.value())
        return queryset
    
class AssistentUserFilter(admin.SimpleListFilter):
    title = 'Ассистенты'
    parameter_name = 'assistent_user'

    def lookups(self, request, model_admin):
        assistent_user = User.objects.filter(role='assistent')
        return [
            (user.id, f'{user.first_name} {user.last_name}' if user.first_name else user.username) for user in assistent_user
        ]

    def queryset(self, request, queryset):
        if self.value():
            return queryset.filter(assistent__id = self.value())
        return queryset

class StudentUserFilter(admin.SimpleListFilter):
    title = 'Ученики'
    parameter_name = 'student_user'

    def lookups(self, request, model_admin):
        student_user = User.objects.filter(role='student')
        return [
            (user.id, f'{user.first_name} {user.last_name}' if user.first_name else user.username) for user in student_user
        ]

    def queryset(self, request, queryset):
        if self.value():
            return queryset.filter(student__id = self.value())
        return queryset

@admin.register(Course)
class CustomCourseAdmin(admin.ModelAdmin):
    fieldsets = (
        ('О курсе', {'fields' : ('title', 'description', 'teacher', 'logo', 'created_at',)}),
    )
    add_fieldsets = (
        ('О курсе', {'fields' : ('title', 'description', 'teacher', 'logo',)}),
    )

    list_display = ('title', 'teacher_full_name')
    readonly_fields = ['created_at',]
    save_on_top=True
    ordering = ('title',)
    list_filter = [TeacherUserFilter,]
    search_fields = ('title', 'description', 'teacher__first_name', 'teacher__last_name')
    list_per_page = 25

    def get_fieldsets(self, request, obj=None):
        if obj:
            return self.fieldsets
        return self.add_fieldsets
    
    @admin.display(description='Преподаватель')
    def teacher_full_name(self, obj):
        return f'{obj.teacher.first_name} {obj.teacher.last_name}'

class StudentInline(admin.TabularInline):
    model=Enrollment
    extra = 1
    fields = ['student', 'status']
    readonly_fields = ['student']


@admin.register(Group)
class CustomGroupAdmin(admin.ModelAdmin):
    fieldsets = (
        ('О группе', {'fields': ('invite_code','title', 'course', 'assistent', 'created_at', 'is_finished', 'finish_date' )}),
    )
    add_fieldsets = (
        ('О группе', {'fields': ('title', 'course', 'assistent', )}),
    )
    list_display = ['invite_code','title', 'course__title', 'assistent_full_name', 'group_progress']
    ordering = ('title',)
    readonly_fields = ['created_at', 'invite_code']
    list_filter = [AssistentUserFilter, 'is_finished']
    save_on_top=True
    search_fields = ['title', 'course__title', 'assistent__first_name', 'assistent__last_name']
    list_per_page = 25
    inlines = [StudentInline]
    def get_fieldsets(self, request, obj=None):
        if obj:
            return self.fieldsets
        return self.add_fieldsets
    
    @admin.display(description='Ассистент')
    def assistent_full_name(self, obj):
        if obj.assistent:
            return f'{obj.assistent.first_name} {obj.assistent.last_name}'
        return 'Нет ассистента'
    
    @admin.display(description='Прогресс группы')
    def group_progress(self, obj):
        if obj.is_finished:
            return 'Обучение завершено'
        return 'Обучение продолжается'
    
@admin.register(Enrollment)
class CustomEnrollmentAdmin(admin.ModelAdmin):
    fieldsets = (
        ('О регистрации ученика', {'fields': ('student', 'course', 'group', 'enrolled_at', 'status')}),
    )
    add_fieldsets = (
        ('О регистрации ученика', {'fields': ('student', 'course', 'group',)}),
    )
    list_display = ['student_full_name', 'course__title', 'group__title', 'status']
    save_on_top = True
    readonly_fields = ['enrolled_at']
    list_filter = [StudentUserFilter, 'course__title', 'group__title', 'status']
    search_fields = ['student__first_name', 'student__last_name', 'course__title', 'group__title']
    list_per_page = 25

    def get_fieldsets(self, request, obj=None):
        if obj:
            return self.fieldsets
        return self.add_fieldsets
    
    @admin.display(description='Студент')
    def student_full_name(self, obj):
        return f'{obj.student.first_name} {obj.student.last_name}'
    
@admin.register(Assigment)
class CustomAssigmentAdmin(admin.ModelAdmin):
    fieldsets = [
        ['Курс и группа' , {'fields': ['enrollment']}],
        ['Урок' , {'fields': ['topic']}],
        ['Задание' , {'fields': ['title', 'description', 'file']}],
        ['Доп. инфо' , {'fields': ['created_at', 'deadline', 'max_points']}],
    ]
    add_fieldsets = [
        ['Курс' , {'fields': ['enrollment']}],
        ['Урок' , {'fields': ['topic']}],
        ['Задание' , {'fields': ['title', 'description', 'file']}],
        ['Доп. инфо' , {'fields': ['deadline', 'max_points']}],
    ]
    
    list_display = ['topic', 'title', 'course_group', 'deadline', 'max_points']
    save_on_top=True
    list_filter = ['enrollment__group__title', 'enrollment__course__title' ]
    readonly_fields = ['created_at']
    ordering = ['created_at']
    search_fields = ['enrollment__course__title', 'enrollment__group__title', 'title', 'topic', 'descriiption']
    list_per_page = 25

    def get_fieldsets(self, request, obj=None):
        if obj:
            return self.fieldsets
        return self.add_fieldsets

    @admin.display(description='Курс и группа')
    def course_group(self, obj):
        return f'{obj.enrollment.course.title} / {obj.enrollment.group.title}'

class FileInline(admin.TabularInline):
    model=SubmittedFile
    extra = 1

@admin.register(Submission)
class CustomSubmissionAdmin(admin.ModelAdmin):
    fieldsets = [
        ['О решении', {'fields': ['student', 'assigment', 'version', 'status', 'student_comment', 'submitted_at']}],
    ]

    add_fieldsets = [
        ['О решении', {'fields': ['student', 'assigment', 'student_comment']}],
    ]
    readonly_fields = ['submitted_at',]
    list_display = ['student_full_name', 'assigment__title', 'version', 'submitted_at']
    save_on_top = True
    search_fields = ['student__first_name', 'student__last_name', 'assigment__title']
    ordering = ['submitted_at']
    list_filter = [StudentUserFilter, 'assigment__enrollment__course__title', 'assigment__enrollment__group__title', 'status']
    list_per_page = 25
    inlines = [FileInline]

    def get_fieldsets(self, request, obj=None):
        if obj:
            return self.fieldsets
        return self.add_fieldsets
    
    @admin.display(description='Студент')
    def student_full_name(self, obj):
        return f'{obj.student.first_name} {obj.student.last_name}'
    
@admin.register(SubmittedFile)
class CustomSubmittedFilesAdmin(admin.ModelAdmin):
    fieldsets = [
        ['О приложении к решению', {'fields': ['submission', 'file', 'original_name', 'uploaded_at']}],
    ]

    add_fieldsets = [
        ['О приложении к решению', {'fields': ['submission', 'file', 'original_name']}],
    ]

    readonly_fields=['uploaded_at',]
    save_on_top = True
    list_display = ['student_full_name', 'submission__assigment__title', 'original_name', 'uploaded_at']
    search_fields = ['submission__student__first_name', 'submission__student__last_name', 'submission__assigment__title']
    ordering = ['uploaded_at']
    list_filter = ['submission__assigment__enrollment__course__title', 'submission__assigment__enrollment__group__title', 'submission__status']
    list_per_page = 25

    def get_fieldsets(self, request, obj=None):
        if obj:
            return self.fieldsets
        return self.add_fieldsets
    
    @admin.display(description='Студент')
    def student_full_name(self, obj):
        return f'{obj.submission.student.first_name} {obj.submission.student.last_name}'
    
@admin.register(Feedback)
class CustomFeedbackAdmin(admin.ModelAdmin):
    fieldsets = [
        ['Данные отзыва преподавателя', {'fields': ['submission', 'teacher', 'comment', 'points', 'status_after_review', 'created_at']}],
    ] 
    add_fieldsets = [
        ['Данные отзыва преподавателя', {'fields': ['submission', 'teacher', 'comment', 'points', 'status_after_review',]}],
    ] 
    readonly_fields = ['created_at']
    list_display = ['student_full_name', 'teacher_full_name', 'status_after_review', 'created_at']
    save_on_top=True
    list_filter = [TeacherUserFilter, StudentUserFilter, 'submission__assigment__enrollment__course__title', 'submission__assigment__enrollment__group__title', 'status_after_review']
    ordering = ['created_at']
    search_fields = ['submission__student__first_name', 'submission__student__last_name', 'teacher__first_name', 'teacher__last_name', 'comment']
    list_per_page = 25
    def get_fieldsets(self, request, obj=None):
        if obj:
            return self.fieldsets
        return self.add_fieldsets
    
    @admin.display(description='Преподаватель')
    def teacher_full_name(self, obj):
        return f'{obj.teacher.first_name} {obj.teacher.last_name}'
    
    @admin.display(description='Студент')
    def student_full_name(self, obj):
        return f'{obj.submission.student.first_name} {obj.submission.student.last_name}'
    
@admin.register(Notification)
class CustomNotificationAdmin(admin.ModelAdmin):
    fieldsets = [
        ['Информация Уведомления', {'fields': ['user', 'text', 'link', 'is_read', 'created_at']}]
    ]

    add__fieldsets = [
        ['Информация Уведомления', {'fields': ['user', 'text', 'link',]}]
    ]
    readonly_fields = ['created_at']
    list_display = ['user_full_name', 'link', 'is_read', 'created_at']
    search_fields = ['user__first_name', 'user__last_name', 'text']
    save_on_top=True
    list_per_page = 25
    ordering = ['created_at']
    def get_fieldsets(self, request, obj=None):
        if obj:
            return self.fieldsets
        return self.add_fieldsets
    @admin.display(description='Пользователь')
    def user_full_name(self, obj):
        return f'{obj.user.first_name} {obj.user.last_name}'