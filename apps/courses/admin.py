from django.contrib import admin
from django.utils.html import format_html
from .models import Course, Lesson, Module, Category, Lead
from django import forms

class LessonInline(admin.StackedInline):
    model = Lesson
    extra = 0
    readonly_fields = ['updated', 'display_image', 'display_video']
    fields = ['title', 'video', 'thumbnail', 'updated', 'display_image', 'display_video']

    def display_image(self, obj):
        if obj.thumbnail:
            return format_html(f"<img src='{obj.thumbnail.url}' width='200' />")
        return "No image"

    display_image.short_description = "Thumbnail Preview"

    def display_video(self, obj):
        if obj.video:
            return format_html(
                f"<video width='320' height='240' controls><source src='{obj.video.url}' type='video/mp4'>Your browser does not support the video tag.</video>")
        return "No video"

    display_video.short_description = "Video Preview"


class ModuleInline(admin.StackedInline):
    model = Module
    extra = 0
    show_change_link = True


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ['title', 'status']
    list_filter = ['status']
    fields = ['title', 'description', 'status', 'image', 'display_image']
    readonly_fields = ['display_image']
    inlines = [ModuleInline]

    def display_image(self, obj):
        if obj.image:
            return format_html(f"<img src='{obj.image.url}' width='300' />")
        return "No image"

    display_image.short_description = "Image Preview"


@admin.register(Module)
class ModuleAdmin(admin.ModelAdmin):
    list_display = ['title', 'course']
    inlines = [LessonInline]
    search_fields = ['title']


class LessonForm(forms.ModelForm):
    class Meta:
        model = Lesson
        fields = '__all__'

    def clean_module(self):
        module = self.cleaned_data.get('module')
        if not module:
            raise forms.ValidationError("Module is required.")
        return module

@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ['title', 'module', 'updated']
    readonly_fields = ['updated', 'display_image', 'display_video', 'video_duration', 'id']
    fields = ['module', 'title', 'description', 'video', 'thumbnail',
              'updated', 'display_image', 'display_video', 'video_duration']


    def display_image(self, obj):
        if obj.thumbnail:
            return format_html(f"<img src='{obj.thumbnail.url}' width='200' />")
        return "No image"

    display_image.short_description = "Thumbnail Preview"

    def display_video(self, obj):
        if obj.video:
            return format_html(
                f"<video width='320' height='240' controls><source src='{obj.video.url}' type='video/mp4'>Your browser does not support the video tag.</video>")
        return "No video"

    display_video.short_description = "Video Preview"


@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
    list_display = ['name', 'phone', 'status', 'created_at']
    search_fields = ('name', 'phone')
    list_filter = ['status', 'created_at']
    list_editable = ['status']




@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name']
    prepopulated_fields = {'slug': ('name',)}


