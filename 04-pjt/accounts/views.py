from django.shortcuts import render, redirect
from django.contrib.auth import login as auth_login
from django.contrib.auth import logout as auth_logout
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods, require_POST
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm
from .forms import CustomUserCreationForm, CustomUserChangeForm
from django.shortcuts import get_object_or_404
from django.contrib.auth import get_user_model
from django.views.decorators.http import require_safe


# F406: 로그인
@require_http_methods(['GET', 'POST'])
def login(request):
    if request.user.is_authenticated:
        return redirect('books:index')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            auth_login(request, form.get_user())
            return redirect('books:index')
    else:
        form = AuthenticationForm(request)

    context = {
        'form': form,
    }
    return render(request, 'accounts/login.html', context)


# F407: 로그아웃 (POST 전용)
@require_POST
def logout(request):
    if request.user.is_authenticated:
        auth_logout(request)
    return redirect('books:index')


# F408: 회원가입 (가입 후 자동 로그인)
@require_http_methods(['GET', 'POST'])
def signup(request):
    if request.user.is_authenticated:
        return redirect('books:index')

    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            genres = form.cleaned_data.get('interested_genres')
            if genres:
                user.interested_genres = ','.join(genres)
            user.save()
            auth_login(request, user)
            return redirect('books:index')
    else:
        form = CustomUserCreationForm()

    context = {'form': form}
    return render(request, 'accounts/signup.html', context)


# F409: 회원정보수정
@login_required
@require_http_methods(['GET', 'POST'])
def update(request):
    if request.method == 'POST':
        form = CustomUserChangeForm(request.POST, instance=request.user)
        if form.is_valid():
            user = form.save(commit=False)
            genres = form.cleaned_data.get('interested_genres')
            if genres:
                user.interested_genres = ','.join(genres)
            else:
                user.interested_genres = ''
            user.save()
            return redirect('books:index')
    else:
        # DB의 문자열을 리스트로 분리하여 초기 선택 상태로 전달
        initial_genres = []
        if request.user.interested_genres:
            initial_genres = [g.strip() for g in request.user.interested_genres.split(',') if g.strip()]
        form = CustomUserChangeForm(instance=request.user, initial={'interested_genres': initial_genres})

    context = {'form': form}
    return render(request, 'accounts/update.html', context)


# F410: 회원탈퇴 (POST 전용)
@login_required
@require_POST
def delete(request):
    request.user.delete()
    auth_logout(request)  # 탈퇴 후 세션 지우기
    return redirect('books:index')


# F411: 비밀번호 변경
@login_required
@require_http_methods(['GET', 'POST'])
def change_password(request):
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  # 변경 후 강제 로그아웃 방지
            return redirect('books:index')
    else:
        form = PasswordChangeForm(request.user)

    context = {
        'form': form,
    }
    return render(request, 'accounts/change_password.html', context)

@login_required
@require_safe
def profile(request, username):
    User = get_user_model()
    person = get_object_or_404(User, username=username)
    context = {
        'person': person,
    }
    return render(request, 'accounts/profile.html', context)