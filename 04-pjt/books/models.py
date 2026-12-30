from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator

class Book(models.Model):
    title = models.CharField(max_length=100, verbose_name='제목')
    description = models.TextField(verbose_name='설명')
    # 1 이상 10 이하의 정수만 허용하도록 검증기 추가
    customer_review_rank = models.PositiveIntegerField(
        verbose_name='평점',
        validators=[
            MinValueValidator(1, message='평점은 최소 1점 이상이어야 합니다.'),
            MaxValueValidator(10, message='평점은 최대 10점 이하이어야 합니다.')
        ]
    )
    author = models.CharField(max_length=100, verbose_name='저자')
    author_info = models.TextField(blank=True, null=True, verbose_name='작가 정보')
    author_works = models.TextField(blank=True, null=True, verbose_name='작가 대표작')

    def __str__(self):
        return self.title