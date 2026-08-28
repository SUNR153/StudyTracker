from django.contrib import admin
from .models import User
from django.contrib.auth.admin import UserAdmin
# Register your models here.
# admin.site.register(User)
@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = (
        ('Данные авторизации', {'fields': ('email', 'password', 'is_active')}),
        ('Персональная информация', {'fields': ('first_name', 'last_name', 'username')}),
        ('Данные доступа', {'fields': ('is_superuser', 'is_staff', 'groups', 'role')}),
        ('Дополнительная информация', {'fields': ('date_joined', 'last_login')}),
        
    )
    add_fieldsets = (
        ('Данные авторизации', {'fields': ('email', 'password1', 'password2')}),
        ('Персональная информация', {'fields': ('first_name', 'last_name')}),
        ('Данные доступа', {'fields': ( 'role',)}),
    )
    list_display = ('email', 'username', 'is_active', 'role', 'is_superuser')
    search_fields = ('email', 'first_name', 'last_name', 'role')
    filter_horizontal = ('groups',)
    list_filter = ('role', 'is_active', 'is_staff', 'is_superuser')
    save_on_top = True
    readonly_fields = ['date_joined', 'last_login']