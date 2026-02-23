import os
import json
from django.db.models import Prefetch
from django.http import Http404, JsonResponse
from django.http.response import FileResponse, HttpResponseRedirect
from django.shortcuts import render, get_object_or_404, redirect
from apps.courses.models import Course, Lesson, Lead, UserTrack
from apps.enrollments.models import EnrolledCourse

def courses(request, course_slug=None, lesson_slug=None):
    if course_slug:
        course = get_object_or_404(Course, slug=course_slug)
    else:
        course = Course.objects.first()

    enrollment = None
    if request.user.is_authenticated:
        enrollment = EnrolledCourse.objects.filter(user=request.user, course=course, is_active=True).first()

    modules = course.modules.all().prefetch_related(
        Prefetch('lessons', queryset=Lesson.objects.order_by('id').prefetch_related(
            Prefetch('users', queryset=UserTrack.objects.filter(user=request.user), to_attr='user_track')
        ))
    )

    selected_lesson = None
    if lesson_slug:
        selected_lesson = get_object_or_404(Lesson, slug=lesson_slug, module__course=course)
    else:
        all_lessons = Lesson.objects.filter(module__course=course).order_by('id')
        selected_lesson = all_lessons.first() if all_lessons.exists() else None

    template_name = "course-lesson.html"
    context = {
        'course': course,
        'modules': modules,
        'selected_lesson': selected_lesson,
        'enrollment': enrollment,
        'all_lessons': Lesson.objects.filter(module__course=course).order_by('id'),
    }
    return render(request, template_name, context)


def serve_protected_video(request, pk):
    print(pk, flush=True)
    lesson = get_object_or_404(Lesson, pk=pk)
    course = lesson.module.course
    if not request.user.is_authenticated:
        raise Http404("Sizga ruxsat yo‘q")

    # enrollment = EnrolledCourse.objects.filter(user=request.user, course=course, is_active=True).first()
    # if not enrollment or not enrollment.has_access(request.user):
    #     raise Http404("Sizga ruxsat yo‘q")

    video_path = lesson.video.path
    if os.path.exists(video_path):
        return FileResponse(open(video_path, 'rb'), content_type='video/mp4')
    raise Http404("Video topilmadi")

def get_video_progress(request):
    lesson_id = request.GET.get('lesson_id')
    if lesson_id and request.user.is_authenticated:
        lesson = get_object_or_404(Lesson, id=lesson_id)
        track = UserTrack.objects.filter(user=request.user, lesson=lesson).first()
        watch_pos = track.watched_seconds if track else 0
        return JsonResponse({'watch_pos': watch_pos})
    return JsonResponse({'watch_pos': 0})


def track_watch_progress(request):
    print("watch", flush=True)
    if not request.user.is_authenticated:
        return JsonResponse({"status": 401}, status=401)

    if request.method != "POST":
        return JsonResponse({"status": 405}, status=405)

    if not request.body:
        return JsonResponse({"status": 400}, status=400)

    data = json.loads(request.body)
    lesson_id = data.get('video_id')
    watched_seconds = data.get('watched_seconds', 0)

    if not lesson_id or watched_seconds < 0:
        return JsonResponse({"status": 400}, status=400)

    lesson = get_object_or_404(Lesson, id=lesson_id)
    track, created = UserTrack.objects.get_or_create(
        user=request.user, lesson=lesson, defaults={'watched_seconds': watched_seconds}
    )

    track.watched_seconds = max(track.watched_seconds, watched_seconds)
    percentage = (track.watched_seconds / lesson.video_duration * 100) if lesson.video_duration else 0

    if percentage >= 90:
        track.is_completed = True
        track.is_active = False  # Deactivate when completed
    elif watched_seconds > 0:
        track.is_active = True  # Activate when watching starts
        track.is_completed = False
    else:
        track.is_active = False
        track.is_completed = False

    track.save()

    all_lessons = Lesson.objects.filter(module__course=lesson.module.course).order_by('id')
    current_index = list(all_lessons).index(lesson)
    if track.is_completed and current_index + 1 < len(all_lessons):
        next_lesson = all_lessons[current_index + 1]
        UserTrack.objects.get_or_create(
            user=request.user, lesson=next_lesson, defaults={'watched_seconds': 0, 'is_completed': False, 'is_active': True}
        )

    return JsonResponse({
        "status": "ok",
        "watched_seconds": track.watched_seconds,
        "is_completed": track.is_completed,
        "is_active": track.is_active
    })



def _clean_phone_number(phone: str) -> str:
    if not phone:
        raise ValueError("Telefon raqami kiritilmagan")
    cleaned = ''.join(c for c in phone if c.isdigit())
    if len(cleaned) == 9 and cleaned.startswith('9'):
        return cleaned
    elif len(cleaned) == 12 and cleaned.startswith('998'):
        return cleaned[3:]
    else:
        raise ValueError("Noto'g'ri telefon raqami formati. Iltimos, +998XXXXXXXXX yoki 9XXXXXXXX formatida kiriting.")

def webinar(request):
    if request.method == 'POST':
        try:
            name = request.POST.get('name', '').strip()
            if not name:
                return JsonResponse(
                    {'success': False, 'error': 'Ism kiritilmagan'},
                    status=400
                )

            phone = request.POST.get('phone', '').strip()
            # try:
            #     phone = _clean_phone_number(phone)
            # except ValueError as e:
            #     return JsonResponse(
            #         {'success': False, 'error': str(e)},
            #         status=400
            #     )

            initial_capitalize = request.POST.get('initial_capitalize', '').strip()
            obstacle_to_start = request.POST.get('obstacle_to_start', '').strip()

            lead = Lead(
                name=name,
                phone=phone,
                initial_investment=initial_capitalize,
                obstacle_to_start=obstacle_to_start,
                is_later_call=request.GET.get('type', '') == 'later_call'
            )
            lead.save()

            return redirect('thanks')

        except Exception as e:
            return JsonResponse(
                {'success': False, 'error': 'Xatolik yuz berdi. Iltimos, qaytadan urinib ko\'ring.'},
                status=500
            )

    webinar_type = request.GET.get('type', '')
    return render(request, 'webinar.html', {'type': webinar_type})

def thanks(request):
    return render(request, 'thanks.html')