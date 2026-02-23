from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import TemplateView
from django.shortcuts import get_object_or_404, redirect
from apps.courses.models import Course
from apps.enrollments.models import EnrolledCourse, EnrolmentStatus


class StudentDashboardView(LoginRequiredMixin, UserPassesTestMixin, TemplateView):
    template_name = 'student/student-dashboard.html'

    def test_func(self):
        return self.request.user.is_authenticated and self.request.user.role == 'student'

    def handle_no_permission(self):
        return redirect('home')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        enrolled_courses = EnrolledCourse.objects.filter(user=user, is_active=True)

        context['user'] = user
        context['total_courses_taken'] = enrolled_courses.count()
        context['courses_enrolled'] = enrolled_courses.count()
        context['active_courses'] = enrolled_courses.filter(status=EnrolmentStatus.PROGRESS).count()
        context['courses_completed'] = enrolled_courses.filter(status=EnrolmentStatus.COMPLETED).count()
        context['total_fees_paid'] = 0
        context['enrolled_courses'] = enrolled_courses.select_related('course')[:5]
        return context