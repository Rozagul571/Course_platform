from django.contrib import admin
from .models import EnrolledCourse

@admin.register(EnrolledCourse)
class EnrolledCourseAdmin(admin.ModelAdmin):
    list_display = ('user', 'course', 'enrolled_at', 'status', 'progress')
    list_filter = ('status',)
    # search_fields = ('course__title')