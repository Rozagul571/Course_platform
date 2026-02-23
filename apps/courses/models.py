import uuid
from django.db import models
from django.utils.text import slugify
from django_ckeditor_5.fields import CKEditor5Field
from apps.accounts.models import User
from moviepy import VideoFileClip


class PublishStatus(models.TextChoices):
    PUBLISHED = "publish", "Published"
    COMING_SOON = "soon", "Coming Soon"
    DRAFT = "draft", "Draft"

class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(unique=True, blank=True, null=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

class Course(models.Model):
    category = models.ForeignKey('Category', on_delete=models.SET_NULL, null=True, related_name="courses")
    title = models.CharField(max_length=120)
    description = models.TextField(blank=True, null=True)
    image = models.ImageField(blank=True, null=True, upload_to='images/')
    status = models.CharField(max_length=10, choices=PublishStatus.choices, default=PublishStatus.DRAFT)
    slug = models.SlugField(unique=True, blank=True, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title)
            slug = base_slug
            counter = 1
            while Course.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def get_display_name(self):
        return f"{self.title} - Course"

    def get_thumbnail(self):
        if not self.image:
            return None
        return self.image.url

    def get_display_image(self):
        if not self.image:
            return None
        return self.image.url

    @property
    def is_published(self):
        return self.status == PublishStatus.PUBLISHED


class Module(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='modules')
    title = models.CharField(max_length=250)

    def __str__(self):
        return self.title


class Lesson(models.Model):
    module = models.ForeignKey(Module, on_delete=models.CASCADE, related_name='lessons')
    title = models.CharField(max_length=120)
    description = CKEditor5Field(config_name='extends', verbose_name="Description", null=True, blank=True)
    thumbnail = models.ImageField(blank=True, null=True, upload_to='images/')
    video = models.FileField(blank=True, null=True, upload_to='videos/')
    status = models.CharField(max_length=10, choices=PublishStatus.choices, default=PublishStatus.PUBLISHED)
    slug = models.SlugField(unique=True, blank=True, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)
    video_duration = models.FloatField(blank=True, null=True)

    class Meta:
        ordering = ['id']

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title)
            slug = base_slug
            counter = 1
            while Lesson.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug

        if self.video:
            try:
                video_path = self.video.path
                if os.path.exists(video_path):
                    video = VideoFileClip(video_path)
                    self.video_duration = video.duration
                    video.close()
                else:
                    self.video_duration = 0
            except Exception:
                self.video_duration = 0

        super().save(*args, **kwargs)


        if not Lesson.objects.exists():
            self.is_active = True
        else:
            first_module = Module.objects.order_by('id').first()
            if self.module == first_module and self.id == Lesson.objects.filter(module=first_module).order_by(
                    'id').first().id:
                self.is_active = True
            else:
                self.is_active = False
        super().save(*args, **kwargs)

    def get_display_name(self):
        return f"{self.title}"

    @property
    def is_coming_soon(self):
        return self.status == PublishStatus.COMING_SOON

    @property
    def has_video(self):
        return self.video is not None

class UserTrack(models.Model):
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='users')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='users')
    watched_seconds = models.FloatField(default=0)
    is_completed = models.BooleanField(default=False)
    is_active = models.BooleanField(default=False)

    class Meta:
        unique_together = ('lesson', 'user')

    @staticmethod
    def calculate_percentage(length, progress):
        if length == 0:
            return 0
        return (progress / length) * 100

    @staticmethod
    def is_complete(percentage):
        return percentage >= 90


class Lead(models.Model):
    STATUS = (
        ('new', 'Yangi'),
        ('accepted', 'Qabul qildi'),
        ('cancelled', 'Rad etdi'),
    )
    status = models.CharField(max_length=20, choices=STATUS, default='new')
    name = models.CharField(max_length=120)
    phone = models.CharField(max_length=15, null=False, blank=False)
    initial_investment = models.CharField(max_length=50, null=False, blank=False)
    obstacle_to_start = models.TextField(null=True, blank=True)
    is_later_call = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class Lead(models.Model):
    STATUS = (
        ('new', 'Yangi'),
        ('accepted', 'Qabul qildi'),
        ('cancelled', 'Rad etdi'),
    )
    status = models.CharField(max_length=20, choices=STATUS, default='new')
    name = models.CharField(max_length=120)
    phone = models.CharField(max_length=15, null=False, blank=False)
    initial_investment = models.CharField(max_length=50, null=False, blank=False)
    obstacle_to_start = models.TextField(null=True, blank=True)
    is_later_call = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
