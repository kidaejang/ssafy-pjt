from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator

# Create your models here.

class Book(models.Model):
    title = models.CharField(max_length=100)
    description = models.TextField()
    rating = models.DecimalField(
        max_digits=1, decimal_places=0,
        validators=[
            MinValueValidator(0),
            MaxValueValidator(5)
        ]
    )
    author = models.CharField(max_length=50)

    # user : book 1:N
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='books')

    # 표시 
    def __str__(self):
        return self.title

class Thread(models.Model):
    title = models.CharField(max_length=100)
    content = models.TextField()
    read_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # book : thread 1:N
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='threads')    

    # user : thread 1:N
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='threads')

    # like
    # user : thread M:N
    like_users = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='liked_threads', blank=True)

    # 표시 
    def __str__(self):
        return self.title

## 접근 시
# 특정 회원이 작성한 모든 도서
# user.books.all()

# 특정 도서에 작성된 모든 쓰레드
# book.threads.all()