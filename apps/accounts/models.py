from django.contrib.auth.base_user import BaseUserManager
from django.contrib.auth.models import AbstractUser
from django.db import models

from apps.accounts.managers import CustomUserManager


class UserRole(models.TextChoices):
    STUDENT = 'student', 'Student'
    INSTRUCTOR = 'instructor', 'Instructor'
    ADMIN = 'admin', 'Admin'

class User(AbstractUser):
    username = None
    phone_number = models.CharField(max_length=15, unique=True, null=False, blank=False)
    role = models.CharField(max_length=20, choices=UserRole.choices, default=UserRole.STUDENT, null=False, blank=False)
    is_active = models.BooleanField(default=True)

    USERNAME_FIELD = 'phone_number'
    REQUIRED_FIELDS = []

    objects = CustomUserManager()

    def __str__(self):
        return self.first_name

