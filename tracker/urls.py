from django.urls import path
from .views import *

urlpatterns = [
    path('', home, name='home'),
    path('invite/', invite_page, name='invite-page'),
    path('my-courses/', student_main_page, name='student-main-page'),
]
