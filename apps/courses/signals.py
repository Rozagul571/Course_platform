
import subprocess
from django.db.models.signals import post_save
from django.dispatch import receiver
from apps.courses.models import Lesson

@receiver(post_save, sender=Lesson)
def set_video_duration(sender, instance, **kwargs):
    if instance.video and (not instance.video_duration or instance.video_duration == 0):
        try:
            result = subprocess.run([
                "ffprobe", "-v", "error",
                "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1",
                instance.video.path
            ], capture_output=True, text=True)
            duration = float(result.stdout.strip())
            instance.video_duration = round(duration, 2)
            Lesson.objects.filter(pk=instance.pk).update(video_duration=instance.video_duration)
        except Exception as e:
            print(f"Signal Error {e}")
