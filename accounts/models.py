from django.contrib.auth.models import AbstractUser
from django.db import models



# ※ AbstractUser 를 상속하면 username · password · email · last_name · first_name 등 기본 필드를 그대로 물려받음

class User(AbstractUser):
    gender = models.CharField(max_length=20, blank=True)
    age = models.PositiveIntegerField(null=True, blank=True)

    weekly_reading_time = models.FloatField(default=0)
    annual_reading_count = models.PositiveIntegerField(default=0)

    profile_image = models.ImageField(
        upload_to='profiles/',
        blank=True,
    )

    # 팔로우 기능은 M:N 관계
    followings = models.ManyToManyField(
        'self',
        symmetrical=False,
        related_name='followers',
        blank=True,
    )