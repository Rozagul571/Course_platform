from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import redirect
from django.views.generic import TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView
from apps.enrollments.models import EnrolledCourse
from apps.courses.models import Course
class StudentProfileView(LoginRequiredMixin, UserPassesTestMixin, TemplateView):
    template_name = 'student/student-profile.html'

    def test_func(self):
        return self.request.user.is_authenticated and self.request.user.role == 'student'

    def handle_no_permission(self):
        return redirect('home')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        context['user'] = user
        return context



class StudentEnrolledCoursesView(LoginRequiredMixin, ListView):
    model = EnrolledCourse
    template_name = 'student/student-enrolled-courses.html'
    context_object_name = 'enrollments'

    def get_queryset(self):
        return EnrolledCourse.objects.filter(user=self.request.user, is_active=True).prefetch_related('course__category')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['course'] = Course.objects.filter(status='publish').first()  # Masalan, birinchi kurs
        return context
    #
    # def handle_no_permission(self):
    #     return redirect('login')