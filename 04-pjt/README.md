## 개요

1. 프로젝트명: ThRead - 회원 인증 및 AI 작가 정보 제공 도서 관리 서비스
2. 프로젝트 목표: Django Model·ORM, Form, Authentication System을 활용하여 회원 관리와 도서 CRUD를 구현하고, Wikipedia API와 생성형 AI를 연동하여 작가 소개 및 대표작 정보를 제공하기
3. 진행일자: 2026.10.29
4. 팀원: 미기재

## 구현 내용 (학습한 내용)

1. 학습한 기본 문법

    1. Django ORM으로 도서 조회하기

        ```python
        books = Book.objects.all()
        book = get_object_or_404(Book, pk=pk)
        ```

        `all()`로 전체 도서를 조회하고, `get_object_or_404()`로 특정 도서를 가져옵니다. 해당 도서가 없으면 404 응답을 반환합니다.

    2. ModelForm으로 입력값 검증 및 저장하기

        ```python
        form = BookForm(request.POST)
        if form.is_valid():
            book = form.save(commit=False)
        ```

        `is_valid()`로 입력값을 검증합니다. `save(commit=False)`는 DB에 바로 저장하지 않고 객체를 반환하므로, 작가 정보를 추가한 뒤 `book.save()`로 저장할 수 있습니다.

    3. 기존 도서 수정하기

        ```python
        form = BookForm(request.POST, instance=book)
        if form.is_valid():
            form.save()
        ```

        `instance`에 기존 도서를 전달하여 새 도서를 생성하지 않고 해당 도서의 정보를 수정합니다.

    4. 로그인 여부와 요청 방식 제한하기

        ```python
        @login_required
        @require_POST
        def delete(request, pk):
            book = get_object_or_404(Book, pk=pk)
            book.delete()
            return redirect('books:index')
        ```

        `login_required`로 로그인 여부를 확인하고, `require_POST`로 삭제 요청을 POST 방식으로 제한합니다. 목록·상세 조회에는 `require_safe`, 등록·수정에는 `require_http_methods(['GET', 'POST'])`를 사용합니다.

    5. 템플릿 상속과 CSRF 토큰 사용하기

        ```html
        {% extends 'base.html' %}

        {% block content %}
          <form action="{% url 'books:create' %}" method="POST">
            {% csrf_token %}
            {{ form.as_p }}
            <button type="submit">제출</button>
          </form>
        {% endblock content %}
        ```

        공통 Navbar와 Bootstrap 설정을 가진 `base.html`을 상속합니다. POST 폼에는 CSRF 토큰을 포함하고, URL 이름을 사용하여 요청 경로를 연결합니다.

    6. API 응답을 JSON으로 변환하기

        ```python
        wiki_res = requests.get(wiki_url, headers=headers, timeout=5)
        if wiki_res.status_code == 200:
            wiki_data = wiki_res.json()
            wiki_summary = wiki_data.get('extract', '')
        ```

        Wikipedia API에 요청하고, 정상 응답이면 JSON의 `extract`에서 작가 요약 정보를 가져옵니다.

2. 세부 수행 코드 중 어려웠던 내용과 새롭게 배운 내용

    1. accounts/models.py, mypjt/settings.py - 커스텀 사용자 모델

        ```python
        class User(AbstractUser):
            gender = models.CharField(
                max_length=10, choices=GENDER_CHOICES,
                blank=True, null=True, verbose_name='성별'
            )
        ```

        ```python
        AUTH_USER_MODEL = 'accounts.User'
        ```

        `AbstractUser`를 상속하여 기본 인증 기능을 사용하면서 성별, 나이, 주간 평균 독서 시간, 연간 독서량, 관심 장르를 추가하는 구조를 학습했습니다. 폼에서는 `get_user_model()`로 설정된 사용자 모델을 가져옵니다.

    2. accounts/forms.py, accounts/views.py - 관심 장르의 리스트와 문자열 변환

        ```python
        genres = form.cleaned_data.get('interested_genres')
        if genres:
            user.interested_genres = ','.join(genres)
        else:
            user.interested_genres = ''
        ```

        회원정보 수정 시 체크박스로 선택한 장르 목록을 쉼표로 연결하여 문자열로 저장합니다. 수정 화면을 열 때에는 `split(',')`으로 다시 나누어 기존 선택 상태를 복원합니다. 선택 항목을 모두 해제한 경우에도 빈 문자열을 저장하도록 처리합니다.

    3. accounts/views.py - 비밀번호 변경 후 로그인 상태 유지

        ```python
        user = form.save()
        update_session_auth_hash(request, user)
        ```

        `PasswordChangeForm`으로 비밀번호를 변경한 뒤 세션의 인증 정보를 갱신하여 로그인 상태를 유지하는 방법을 학습했습니다.

    4. books/models.py, books/forms.py - 평점 범위 검증

        ```python
        validators=[
            MinValueValidator(1, message='평점은 최소 1점 이상이어야 합니다.'),
            MaxValueValidator(10, message='평점은 최대 10점 이하이어야 합니다.')
        ]
        ```

        도서 평점은 1~10점으로 제한합니다. 모델 검증기와 `clean_customer_review_rank()`로 입력값을 검사하고, 입력 위젯에도 `min`, `max` 속성을 지정했습니다.

    5. books/views.py - Wikipedia와 생성형 AI 연결

        ```python
        wiki_url = f"https://ko.wikipedia.org/api/rest_v1/page/summary/{requests.utils.quote(author_name)}"
        ```

        저자 이름을 URL 인코딩하여 Wikipedia 요약을 조회한 뒤, 작가 이름과 요약을 GMS API의 `gpt-5-nano` 모델에 전달합니다. 도서 등록 과정에서 외부 데이터를 수집하고 AI 프롬프트에 연결하는 흐름을 학습했습니다.

    6. books/views.py - AI 응답의 JSON 파싱

        ```python
        ai_data = json.loads(response.choices[0].message.content)
        ```

        `json.loads()`에는 응답 객체 자체가 아닌 `message.content`의 JSON 문자열을 전달해야 합니다. 모델 호출에는 `response_format={"type": "json_object"}`를 지정하고, 응답에서 작가 소개와 대표작을 추출합니다.

    7. books/views.py - 응답 형식 차이와 실패 처리

        ```python
        if isinstance(book.author_works, list):
            book.author_works = ', '.join(book.author_works)
        ```

        대표작이 리스트로 반환되면 문자열로 변환합니다. `author_works` 외에 `works`, `famous_works`, `대표작` 키도 확인합니다. AI 호출이나 응답 처리에 실패하면 대표작에는 기본 안내 문구를 저장하고, 작가 소개에는 Wikipedia 요약이 있으면 이를 사용합니다.

    8. 도서 등록·수정 흐름과 현재 구현 범위

        AI 정보 생성은 도서 등록 시에만 수행합니다. 수정 시에는 `BookForm`의 입력값을 저장하므로 저자를 바꾸어도 소개와 대표작이 자동으로 갱신되지 않습니다. 또한 `Book` 모델에는 작성자 필드가 없어 로그인한 사용자는 모든 도서를 수정·삭제할 수 있습니다.

        실행에 필요한 패키지는 `requirements.txt`로 설치합니다. GMS 키는 `.env.example`을 복사해 만든 `.env` 파일의 `GMS_KEY`에 입력하며, `mypjt/settings.py`에서 읽어 `books/views.py`에서 사용합니다.

## 도서 관리 출력

캡처는 실제 Django 뷰·템플릿을 브라우저에서 실행하여 촬영했습니다. 별도 테스트 DB의 예시 데이터를 사용했으며, 작가 소개·대표작은 화면 확인용 데이터로 실제 AI 호출 성공을 검증한 결과는 아닙니다.

1. 도서 목록 - `/books/index/`

    제목과 설명을 카드 형태로 표시하고, `Detail` 버튼으로 상세 화면에 이동합니다. 비로그인 상태에서는 `INDEX`, `LOGIN`, `SIGNUP` 메뉴를 표시합니다.

    ![도서 목록](./docs/screenshots/01-books-index.png)

2. 도서 상세 - `/books/<pk>/`

    도서 설명, 평점, 저자, 대표작과 작가 소개를 표시합니다. AI 정보가 정확하지 않을 수 있다는 안내 문구도 함께 출력합니다. 로그인한 경우에는 수정·삭제 버튼이 추가됩니다.

    ![도서 상세](./docs/screenshots/02-book-detail.png)

## 회원 관리 출력

1. 회원가입 - `/accounts/signup/`

    기본 회원정보와 성별, 나이, 주간 평균 독서 시간, 연간 독서량, 관심 장르를 입력합니다. 회원가입이 완료되면 자동 로그인 후 도서 목록으로 이동합니다.

    ![회원가입](./docs/screenshots/03-signup.png)

## 느낀점

Django의 모델, 폼, 뷰와 템플릿을 연결하면서 입력한 데이터가 검증·저장되고 화면에 표시되는 흐름을 정리할 수 있었습니다. 회원 인증과 요청 방식 제한을 통해 기능마다 접근 조건을 구분하는 방법도 학습했습니다.

특히 관심 장르를 리스트와 문자열 사이에서 변환하고 AI 응답을 JSON으로 처리하는 과정에서 자료형을 일관되게 다루는 것이 중요하다는 점을 확인했습니다. 앞으로는 API 키 관리, 저자 수정 시 작가 정보 갱신, 작성자별 도서 수정 권한과 테스트를 보완할 수 있습니다.
