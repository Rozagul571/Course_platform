from django.db import models
from django.utils import timezone
from apps.accounts.models import User
from apps.courses.models import Course, Lesson

class EnrolmentStatus(models.TextChoices):
    NEW = "new", "Yangi"
    PROGRESS = "progress", "Jarayonda"
    COMPLETED = "completed", "Tugallangan"

class EnrolledCourse(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='enrollments')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='enrollments')
    lesson = models.ForeignKey(Lesson, on_delete=models.SET_NULL, null=True, blank=True, related_name='enrollments')
    enrolled_at = models.DateTimeField(default=timezone.now)
    status = models.CharField(max_length=20, choices=EnrolmentStatus.choices, default=EnrolmentStatus.NEW)
    progress = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Yozilgan Kurs"
        verbose_name_plural = "Yozilgan Kurslar"
        unique_together = ('user', 'course')

    def __str__(self):
        return f"{self.user.phone_number} - {self.course.title}"

    def update_progress(self, new_progress):
        if 0 <= new_progress <= 100:
            self.progress = new_progress
            self.save()
            return True
        return False

    def has_access(self, user):
        return self.user == user and self.is_active and self.status in [EnrolmentStatus.PROGRESS, EnrolmentStatus.COMPLETED]

