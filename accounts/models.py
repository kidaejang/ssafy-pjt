from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    GENDER_CHOICES = [
        ('남성', '남성'),
        ('여성', '여성'),
    ]
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, blank=True, null=True, verbose_name='성별')
    age = models.PositiveIntegerField(blank=True, null=True, verbose_name='나이')
    weekly_reading_hours = models.PositiveIntegerField(blank=True, null=True, verbose_name='주간 평균 독서 시간(시간)')
    annual_reading_amount = models.PositiveIntegerField(blank=True, null=True, verbose_name='연간 독서량(권)')
    interested_genres = models.CharField(max_length=600, blank=True, null=True, verbose_name='관심 장르')