from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import CreateView
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from apps.courses.models import Course
from .models import EnrolledCourse, EnrolmentStatus

class EnrollCourseView(LoginRequiredMixin, CreateView):
    model = EnrolledCourse
    fields = ['status']
    template_name = 'student/student-enrolled-courses.html'

    def get_success_url(self):
        course = get_object_or_404(Course, id=self.kwargs['course_id'], status='publish')
        first_lesson = course.modules.first().lessons.first()
        return reverse('lessons', kwargs={'course_slug': course.slug, 'lesson_slug': first_lesson.slug})

    def form_valid(self, form):
        course = get_object_or_404(Course, id=self.kwargs['course_id'], status='publish')
        user = self.request.user

        if EnrolledCourse.objects.filter(user=user, course=course).exists():
            return redirect(self.get_success_url())

        form.instance.user = user
        form.instance.course = course
        form.instance.status = EnrolmentStatus.NEW
        response = super().form_valid(form)
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['course'] = get_object_or_404(Course, id=self.kwargs['course_id'], status='publish')
        return context

    def handle_no_permission(self):
        return redirect('login')