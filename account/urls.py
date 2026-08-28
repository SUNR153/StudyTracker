from django.urls import path
from .views import registration, user_login, user_logout, activation

urlpatterns = [
    path('registr/', registration, name='registr'),
    path('login/', user_login, name='login'),
    path('logout/', user_logout, name='logout'),
    path('activate/<uidb64>/<token>/', activation, name='activate'),
]
