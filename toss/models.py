from django.db import models

# Create your models here.
class Toss(models.Model):
    company = models.CharField(max_length=50, verbose_name='실제종목명')
    comments_raw = models.JSONField(default=list, blank=True, verbose_name='원본 댓글 목록')
    comments_filtered = models.JSONField(default=list, blank=True, verbose_name='정제 댓글 목록')
    comments_augmented = models.JSONField(default=list, blank=True, verbose_name='증강 댓글 목록')
    

    q1 = models.FloatField(
        null=True, blank=True, verbose_name='제1사분위수')
    q3 = models.FloatField(
        null=True, blank=True, verbose_name='제3사분위수')
    lower_bound = models.FloatField(
        null=True, blank=True, verbose_name='IQR 하한 임계값')
    upper_bound = models.FloatField(
        null=True, blank=True, verbose_name='IQR 상한 임계값')

    created_at = models.DateTimeField(auto_now_add=True)