from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import (
    AuthenticationForm,
    PasswordChangeForm,
    UserChangeForm,
    UserCreationForm,
)


class CustomAuthenticationForm(AuthenticationForm):
    """로그인 폼"""

    # [STEP 4-1] 위젯 꾸미기 : 필드를 다시 선언하는 방식
    # ※ 로그인 폼은 ModelForm 이 아니라서 Meta.widgets 를 쓸 수 없음 => 같은 이름의 필드를 다시 선언
    username = forms.CharField(
        label='사용자 이름',
        widget=forms.TextInput(
            attrs={'class': 'form-control', 'placeholder': '사용자 이름'}
        ),
    )
    password = forms.CharField(
        label='비밀번호',
        strip=False,
        widget=forms.PasswordInput(
            attrs={'class': 'form-control', 'placeholder': '비밀번호'}
        ),
    )


class CustomUserCreationForm(UserCreationForm):
    """회원가입 폼"""

    class Meta(UserCreationForm.Meta):
        model = get_user_model()
        fields = [
            'username',
            'email',
            'last_name',
            'first_name',
            'gender',
            'age',
            'weekly_reading_time',
            'annual_reading_count',
            'profile_image',
        ]
        widgets = {
            'username': forms.TextInput(
                attrs={'class': 'form-control', 'placeholder': '사용자 이름'}
            ),
        }
    
    password1 = forms.CharField(
        label='비밀번호',
        strip=False,
        widget=forms.PasswordInput(
            attrs={'class': 'form-control', 'placeholder': '비밀번호'}
        ),
    )
    password2 = forms.CharField(
        label='비밀번호 확인',
        strip=False,
        widget=forms.PasswordInput(
            attrs={'class': 'form-control', 'placeholder': '비밀번호 확인'}
        ),
    )


class CustomUserChangeForm(UserChangeForm):
    """회원정보 수정 폼"""

    class Meta(UserChangeForm.Meta):
        model = get_user_model()
        fields = [
            'email',
            'first_name',
            'last_name',
            'gender',
            'age',
            'weekly_reading_time',
            'annual_reading_count',
            'profile_image',
        ]
        password = None
        widgets = {
            'email': forms.EmailInput(
                attrs={'class': 'form-control', 'placeholder': '이메일'}
            ),
            'first_name': forms.TextInput(
                attrs={'class': 'form-control', 'placeholder': '이름'}
            ),
            'last_name': forms.TextInput(
                attrs={'class': 'form-control', 'placeholder': '성'}
            ),
        }


class CustomPasswordChangeForm(PasswordChangeForm):
    """비밀번호 변경 폼"""

    # [STEP 4-1] 위젯 꾸미기
    old_password = forms.CharField(
        label='현재 비밀번호',
        strip=False,
        widget=forms.PasswordInput(
            attrs={'class': 'form-control', 'placeholder': '현재 비밀번호'}
        ),
    )
    new_password1 = forms.CharField(
        label='새 비밀번호',
        strip=False,
        widget=forms.PasswordInput(
            attrs={'class': 'form-control', 'placeholder': '새 비밀번호'}
        ),
    )
    new_password2 = forms.CharField(
        label='새 비밀번호 확인',
        strip=False,
        widget=forms.PasswordInput(
            attrs={'class': 'form-control', 'placeholder': '새 비밀번호 확인'}
        ),
    )
