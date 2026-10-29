from django import forms
from .models import Book

class BookForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = '__all__'
        labels = {
            'title': 'Title',
            'description': 'Description',
            'customer_review_rank': 'Customer review rank',
            'author': 'Author',
        }
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            # 브라우저 입력창에서 1~10만 선택 가능하도록 제한
            'customer_review_rank': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1',
                'max': '10',
            }),
            'author': forms.TextInput(attrs={'class': 'form-control'}),
        }

    # 백엔드 유효성 검사 로직 추가
    def clean_customer_review_rank(self):
        rank = self.cleaned_data.get('customer_review_rank')
        if rank is not None and (rank < 1 or rank > 10):
            raise forms.ValidationError('평점은 1점부터 10점 사이로 입력해야 합니다.')
        return rank
