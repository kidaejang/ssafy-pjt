from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods, require_POST, require_safe
from .models import Book
from .forms import BookForm
import json
import requests
from openai import OpenAI
from django.conf import settings


# F412: 전체 도서 목록 조회
@require_safe
def index(request):
    books = Book.objects.all()
    context = {
        'books': books,
    }
    return render(request, 'books/index.html', context)


# F413: 도서 등록 (로그인 필수)
@login_required
@require_http_methods(['GET', 'POST'])
def create(request):
    if request.method == 'POST':
        form = BookForm(request.POST)
        if form.is_valid():
            book = form.save(commit=False)
            author_name = book.author

            # 1. 위키피디아 API 검색
            wiki_summary = ""
            try:
                wiki_url = f"https://ko.wikipedia.org/api/rest_v1/page/summary/{requests.utils.quote(author_name)}"
                headers = {'User-Agent': 'MyBookService/1.0 (contact@ssafy.com)'}
                wiki_res = requests.get(wiki_url, headers=headers, timeout=5)
                if wiki_res.status_code == 200:
                    wiki_data = wiki_res.json()
                    wiki_summary = wiki_data.get('extract', '')
            except Exception:
                pass

            # 2. GMS API (gpt-5-nano) 호출
            # GMS API Key 및 Base URL을 환경에 맞게 입력 (예: settings.GMS_API_KEY)
            GMS_BASE_URL = "https://gms.ssafy.io/gmsapi/"
            GMS_API_KEY = "REMOVED"

            try:
                # base_url에 안내된 엔드포인트를 지정합니다.
                client = OpenAI(
                    api_key=GMS_API_KEY,
                    base_url=GMS_BASE_URL,
                )

                prompt = f"""
                작가 이름: {author_name}
                위키피디아 정보: {wiki_summary}

                위 정보를 바탕으로 해당 작가의 대표작 목록과 작가 소개 정보를 작성해줘.
                반드시 아래 JSON 키(Key) 이름을 정확히 준수하여 응답해줘.
                {{
                    "author_works": "대표작 도서 제목들을 쉼표로 연결한 문자열 (예: 데미안, 싯다르타, 수레바퀴 아래서)",
                    "author_info": "작가에 대한 요약 소개글"
                }}
                """

                response = client.chat.completions.create(
                    model="gpt-5-nano",  # 명세서 필수 지정 모델
                    messages=[
                        {"role": "system", "content": "You are a helpful assistant that outputs only valid JSON."},
                        {"role": "user", "content": prompt}
                    ],
                    response_format={"type": "json_object"}
                )

                ai_data = json.loads(response.choices[0].message.content)
                book.author_works = (
                    ai_data.get('author_works') 
                    or ai_data.get('works') 
                    or ai_data.get('famous_works') 
                    or ai_data.get('대표작') 
                    or '대표작 정보가 없습니다.'
                )
                if isinstance(book.author_works, list):
                    book.author_works = ', '.join(book.author_works)
                book.author_info = ai_data.get('author_info', '')

            except Exception as e:
                print(f"[AI Generation Error]: {e}")
                book.author_works = "정보를 가져올 수 없습니다."
                book.author_info = wiki_summary if wiki_summary else "정보를 가져올 수 없습니다."

            book.save()
            return redirect('books:detail', book.pk)
    else:
        form = BookForm()

    context = {'form': form}
    return render(request, 'books/create.html', context)


# F415: 도서 정보 수정 (로그인 필수)
@login_required
@require_http_methods(['GET', 'POST'])
def update(request, pk):
    book = get_object_or_404(Book, pk=pk)

    if request.method == 'POST':
        form = BookForm(request.POST, instance=book)
        if form.is_valid():
            form.save()
            return redirect('books:detail', book.pk)
    else:
        form = BookForm(instance=book)

    context = {
        'book': book,
        'form': form,
    }
    return render(request, 'books/update.html', context)


# F416: 도서 삭제 (로그인 필수, POST 전용)
@login_required
@require_POST
def delete(request, pk):
    book = get_object_or_404(Book, pk=pk)
    book.delete()
    return redirect('books:index')

@require_safe
def detail(request, pk):
    book = get_object_or_404(Book, pk=pk)
    context = {
        'book': book,
    }
    return render(request, 'books/detail.html', context)