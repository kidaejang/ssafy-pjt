from django.urls import path
from . import views

app_name = 'toss'
urlpatterns = [
    path('search/', views.search, name='search'),
]
