from django.urls import path
from .views import EnrollCourseView

urlpatterns = [
    path('enroll/<int:course_id>/', EnrollCourseView.as_view(), name='enroll'),
]