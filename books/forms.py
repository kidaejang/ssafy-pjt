from django import forms
from .models import Book, Thread

class BookForm(forms.ModelForm):

    class Meta:
        model = Book
        fields = ('title', 'description', 'rating', 'author')
        # 'user'는 자동으로 지정됨


class ThreadForm(forms.ModelForm):

    class Meta:
        model = Thread
        fields = ('title', 'content', 'read_date')
        widgets = {
            'read_date' : forms.DateInput(
                attrs={'type': 'date'}
            ),
        }