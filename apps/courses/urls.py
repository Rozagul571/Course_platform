from django.contrib import admin
from django.urls import path
from apps.courses import views

urlpatterns = [
    path('webinar/', views.webinar, name='webinar'),
    path('thanks/', views.thanks, name='thanks'),
    path('video/<int:pk>/', views.serve_protected_video, name='serve_protected_video'),
    path('track-watch-progress/', views.track_watch_progress, name='track_watch_progress'),
    path('video-progress/', views.get_video_progress, name='get_video_progress'),
    path('<str:course_slug>/', views.courses, name='courses'),
    path('<str:course_slug>/<str:lesson_slug>/', views.courses, name='lessons'),
]