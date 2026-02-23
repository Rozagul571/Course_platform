from django.urls import path
from . import views

urlpatterns = [
    path('', views.SignUpView.as_view(), name='signup'),
    path('login/', views.login_view, name='login'),
    path('home/', views.home, name='home'),
    path('logout/', views.logout_view, name='logout')
    # path('forgot-password/', vi.login_view, name='forgot_password'),
]