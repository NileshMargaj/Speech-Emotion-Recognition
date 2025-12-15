from django.urls import path
from . import views

app_name = 'emotion_app'

urlpatterns = [
    path('', views.home, name='home'),
    path('upload/', views.upload_audio, name='upload_audio'),
    path('result/<int:result_id>/', views.result, name='result'),
    path('dashboard/', views.dashboard, name='dashboard'),
]