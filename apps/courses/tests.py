import os
import json
import subprocess
from django.conf import settings
from django.test import TestCase
from django.urls import reverse
from apps.accounts.models import User
from apps.courses.models import Course, Module, Lesson

class LessonProgressSignalIntegrationTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            phone_number='+998935715043', password='AI123')
        self.course = Course.objects.create(title="AI Course")
        self.module = Module.objects.create(course=self.course, title="AI Module")
        videos_dir = os.path.join(settings.MEDIA_ROOT, "videos")
        os.makedirs(videos_dir, exist_ok=True)
        self.video_path = os.path.join(videos_dir, "video.mp4")
        self.video_duration = 300
        subprocess.run([
            "ffmpeg", "-f", "lavfi",
            "-i", f"color=c=black:s=320x240:d={self.video_duration}",
            "-pix_fmt", "yuv420p", self.video_path, "-y"
        ], check=True)

        self.lesson = Lesson.objects.create(
            module=self.module,
            title="AI Lesson",
            video="videos/video.mp4"
        )

    def test_video_duration_signal(self):
        self.lesson.refresh_from_db()
        self.assertAlmostEqual(self.lesson.video_duration, self.video_duration, delta=1)

    def test_progress_tracking(self):

        self.client.login(phone_number='+998935715043', password='AI123')
        track_url = reverse('track_watch_progress')

        # 70% progress 210 sekund
        resp = self.client.post(
            track_url,
            data=json.dumps({'video_id': self.lesson.id, 'watched_seconds': 210}),
            content_type='application/json'
        )
        data = resp.json()
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(data['watched_seconds'], 210)
        self.assertFalse(data['is_completed'])
        #270 sekund  90% progress
        resp = self.client.post(
            track_url,
            data=json.dumps({'video_id': self.lesson.id, 'watched_seconds': 270}),
            content_type='application/json'
        )
        data = resp.json()
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(data['watched_seconds'], 270)
        self.assertTrue(data['is_completed'])

    def test_get_video_progress(self):

        self.client.login(phone_number='+998935715043', password='AI123')


        get_url = reverse('get_video_progress') + f"?lesson_id={self.lesson.id}"
        resp = self.client.get(get_url)
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json()['watch_pos'], 0)


        self.client.post(
            reverse('track_watch_progress'),
            data=json.dumps({'video_id': self.lesson.id, 'watched_seconds': 150}),
            content_type='application/json'
        )

        resp = self.client.get(get_url)
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json()['watch_pos'], 150)




# class Solution(object):
#     ...
#
#
# def maximumUniqueSubarray(nums):
#     """
#     :type nums: List[int]
#     :rtype: int
#     """
#     new_list = []
#     total = []
#     for _, i in enumerate(nums):
#         print(nums[_])
#         if nums[_] in new_list:
#             print(new_list)
#             total.append(sum(new_list))
#             new_list.clear()
#             new_list.append(nums[_])
#         else:
#             new_list.append(nums[_])
#     print(total, new_list)
#     return max(total)
#
# print(maximumUniqueSubarray([4,2,4,5,6]))

