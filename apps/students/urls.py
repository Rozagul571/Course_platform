from django.urls import path

from apps.students.views import StudentEnrolledCoursesView
from apps.students.views.dashboard import StudentDashboardView
from apps.students.views.profile import StudentProfileView

urlpatterns = [
    path('dashboard/', StudentDashboardView.as_view(), name='student_dashboard'),
    path('profile/', StudentProfileView.as_view(), name='student_profile'),
    path('enrolled-courses/', StudentEnrolledCoursesView.as_view(), name='student_enrolled_courses'),
]
