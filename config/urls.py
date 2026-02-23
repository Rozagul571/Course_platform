"""
URL configuration for config project.

The `urlpatterns` list routes URLs to vi. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function vi
    1. Add an import:  from my_app import vi
    2. Add a URL to urlpatterns:  path('', vi.home, name='home')
Class-based vi
    1. Add an import:  from other_app.vi import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include

from apps.accounts import views
from config import settings
from apps.courses import views as course_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('courses/', include('apps.courses.urls')),
    path("ckeditor5/", include('django_ckeditor_5.urls')),
    path('home/', views.home, name='home'),
    path('', course_views.webinar, name='webinar'),
    path('accounts/', include('apps.accounts.urls')),
    path('students/', include('apps.students.urls')),
    path('enrollments/', include('apps.enrollments.urls')),

]
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
