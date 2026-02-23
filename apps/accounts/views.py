from django.contrib.auth import authenticate, login, logout
from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.contrib import messages
from django.views.generic import CreateView

from .forms import UserCreationForm, CustomAuthenticationForm
from apps.courses.models import Course

def home(request):
    return render(request, 'index.html')

class SignUpView(CreateView):
    form_class = UserCreationForm
    template_name = 'sign-up.html'
    success_url = reverse_lazy('login')

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, "Hisob muvaffaqiyatli yaratildi")
        return response

    def form_invalid(self, form):
        messages.error(self.request, "Hisob yaratishda xatolik. Iltimos, formani tekshiring.")
        return self.render_to_response(self.get_context_data(form=form))

def login_view(request):
    if request.method == 'POST':
        form = CustomAuthenticationForm(data=request.POST)
        if form.is_valid():
            phone_number = form.cleaned_data['username']
            password = form.cleaned_data['password']
            from django.contrib.auth import get_user_model
            User = get_user_model()
            try:
                user = User.objects.get(phone_number=phone_number)
                if user.check_password(password):
                    login(request, user)
                    first_course = Course.objects.first()
                    if first_course and first_course.slug:
                        return redirect('courses', course_slug=first_course.slug)
                    return redirect('home')
                else:
                    return render(request, 'sign-in.html', {'form': form, 'error': 'Telefon raqam yoki parol noto‘g‘ri.'})
            except User.DoesNotExist:
                return render(request, 'sign-in.html', {'form': form, 'error': 'Telefon raqam yoki parol noto‘g‘ri.'})
        else:
            return render(request, 'sign-in.html', {'form': form, 'error': 'Forma ma’lumotlari noto‘g‘ri.'})
    else:
        form = CustomAuthenticationForm()
    return render(request, 'sign-in.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.success(request, 'Siz chiqib ketdingiz.')
    return redirect('home')