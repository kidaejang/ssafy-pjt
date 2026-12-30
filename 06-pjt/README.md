## 개요

1. 프로젝트명: ThRead - 도서 정보 및 독서 쓰레드 서비스 - 6회차
2. 프로젝트 목표: Django의 인증 기능과 모델 관계를 활용하여 회원 정보, 도서 정보, 독서 쓰레드를 관리하고 팔로우와 좋아요 기능 구현하기
3. 진행일자: 2026.11.05
4. 팀원: 기대상, 나예원

## ERD 모델
![ERD 모델](./docs/Untitled.png)

## 구현 내용 (학습한 내용)

1. 학습한 기본 문법

    1. accounts/models.py, mypjt/settings.py - 커스텀 User 모델

        ```python
        class User(AbstractUser):
            gender = models.CharField(max_length=20, blank=True)
            age = models.PositiveIntegerField(null=True, blank=True)
            weekly_reading_time = models.FloatField(default=0)
            annual_reading_count = models.PositiveIntegerField(default=0)
        ```

        ```python
        AUTH_USER_MODEL = 'accounts.User'
        ```

        AbstractUser를 상속하여 기본 회원 정보에 성별, 나이, 독서 시간, 연간 독서량을 추가했습니다. 회원 모델을 참조할 때는 get_user_model()과 settings.AUTH_USER_MODEL을 사용하는 것을 배웠습니다.

    2. accounts/views.py - 회원가입 및 로그인

        ```python
        form = CustomUserCreationForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            auth_login(request, user)
            return redirect('books:index')
        ```

        회원가입 후 auth_login()으로 바로 로그인 상태가 되도록 구현했습니다. 로그인에서는 CustomAuthenticationForm의 검증 후 form.get_user()로 인증된 회원을 가져옵니다. 이미 로그인한 회원은 회원가입과 로그인 화면에 접근하면 도서 목록으로 이동합니다.

    3. books/forms.py - ModelForm

        ```python
        class BookForm(forms.ModelForm):
            class Meta:
                model = Book
                fields = ('title', 'description', 'rating', 'author')
        ```

        ModelForm을 사용하여 모델에 맞는 입력 양식을 만들고 is_valid()로 검증하는 것을 배웠습니다. ThreadForm에서는 제목, 내용, 독서 날짜만 입력받습니다.

    4. books/models.py - 1:N 관계와 역참조

        ```python
        book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='threads')
        user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='threads')
        ```

        위 코드는 Thread 모델의 관계 필드입니다. 하나의 도서와 회원이 여러 쓰레드를 가질 수 있도록 연결했습니다. 도서 상세 화면에서는 book.threads.all()로 해당 도서의 쓰레드를 조회합니다. CASCADE로 연결된 대상이 삭제되면 관련 데이터도 함께 삭제됩니다.

    5. books/views.py - 목록 조회와 수정

        ```python
        books = Book.objects.all()
        ```

        ```python
        form = BookForm(request.POST, instance=book)
        if form.is_valid():
            form.save()
            return redirect('books:detail', book.pk)
        ```

        objects.all()로 도서 목록을 조회하고, instance에 기존 객체를 전달하여 새 데이터 생성 대신 해당 데이터를 수정하는 것을 배웠습니다. GET 요청에서는 BookForm(instance=book)으로 기존 값을 보여 줍니다.

    6. 로그인 여부와 요청 방식 제한

        ```python
        @login_required
        @require_POST
        def logout(request):
            auth_logout(request)
            return redirect('books:index')
        ```

        login_required로 로그인이 필요한 기능을 구분하고, require_POST로 로그아웃·탈퇴·삭제·팔로우·좋아요 요청을 제한했습니다. 도서 목록과 도서 상세, 사용자 프로필은 require_GET을 사용합니다. POST 양식에는 csrf_token을 넣었습니다.

2. 세부 수행 코드 중 어려웠던 내용과 새롭게 배운 내용

    1. books/views.py - save(commit=False)

        ```python
        thread = form.save(commit=False)
        thread.book = book
        thread.user = request.user
        thread.save()
        ```

        폼에는 없는 도서와 작성자 정보를 저장하기 위해 commit=False를 사용했습니다. 바로 DB에 저장하지 않고 객체를 먼저 만든 뒤, 현재 도서와 로그인한 회원을 연결하여 저장할 수 있다는 것을 배웠습니다. 도서 등록에서도 같은 방식으로 작성자를 지정했습니다.

    2. accounts/models.py - 팔로우 관계

        ```python
        followings = models.ManyToManyField(
            'self',
            symmetrical=False,
            related_name='followers',
            blank=True,
        )
        ```

        회원끼리 연결되는 M:N 관계를 만들었습니다. symmetrical=False로 설정하여 내가 상대방을 팔로우해도 상대방이 자동으로 나를 팔로우하지 않도록 했습니다. follow 뷰에서는 자기 자신을 제외하고, 기존 관계가 있으면 remove(), 없으면 add()를 사용합니다.

    3. books/views.py - 좋아요 추가 및 취소

        ```python
        if thread.like_users.filter(pk=request.user.pk).exists():
            thread.like_users.remove(request.user)
        else:
            thread.like_users.add(request.user)
        ```

        Thread의 like_users 필드를 사용하여 회원과 쓰레드를 M:N 관계로 연결했습니다. exists()로 좋아요 여부를 확인하고, 같은 버튼으로 좋아요와 취소를 처리하는 것을 배웠습니다.

    4. accounts/views.py, accounts/templates/accounts/signup.html - 프로필 이미지 업로드

        ```python
        form = CustomUserCreationForm(request.POST, request.FILES)
        ```

        ```html
        <form
          action="{% url 'accounts:signup' %}"
          method="POST"
          enctype="multipart/form-data"
        >
        ```

        파일을 업로드하려면 일반 입력값뿐 아니라 request.FILES를 폼에 전달하고, HTML의 enctype도 지정해야 한다는 것을 배웠습니다. 프로필 이미지는 ImageField의 upload_to='profiles/'로 저장하며, MEDIA_ROOT와 MEDIA_URL을 설정했습니다. 개발 환경에서는 mypjt/urls.py에서 미디어 URL을 연결합니다.

    5. accounts/views.py - 비밀번호 변경 후 로그인 유지

        ```python
        user = form.save()
        update_session_auth_hash(request, user)
        ```

        비밀번호 변경 후에도 현재 로그인 상태를 유지하기 위해 update_session_auth_hash()를 사용하는 것을 배웠습니다. 회원정보 수정과 비밀번호 변경은 각각 별도의 폼과 화면으로 구성했습니다.

    6. books/models.py - 평점 범위와 소수점 설정

        ```python
        rating = models.DecimalField(
            max_digits=1, decimal_places=0,
            validators=[
                MinValueValidator(0),
                MaxValueValidator(5)
            ]
        )
        ```

        validators로 평점 범위를 0~5로 제한했습니다. DecimalField여도 decimal_places=0이면 소수 평점을 저장하는 설정이 아니라는 점을 확인했습니다. 변경 내용은 books/migrations/0002_alter_book_rating.py에 반영되어 있습니다.

    7. books/forms.py - 날짜 입력 위젯

        ```python
        widgets = {
            'read_date' : forms.DateInput(
                attrs={'type': 'date'}
            ),
        }
        ```

        DateInput에 type='date'를 지정하여 브라우저의 날짜 선택 기능을 사용할 수 있도록 했습니다. 쓰레드에는 독서 날짜와 함께 작성일, 수정일도 저장합니다.

    8. 템플릿 조건과 서버 권한 검사의 차이

        ```django
        {% if request.user == thread.user %}
        ```

        상세 템플릿에서 작성자에게만 수정·삭제 버튼을 보여 주도록 구성했습니다. 다만 버튼을 숨기는 것과 서버에서 권한을 검사하는 것은 다릅니다. 현재 도서 수정, 쓰레드 수정·삭제 뷰에는 작성자 비교가 없어 서버에서도 추가 확인이 필요합니다. 도서 삭제 뷰의 비작성자 분기는 인자를 받지 않는 books:index에 book.pk를 전달하고 있어 수정이 필요합니다.

## 실행 화면 캡처본

### 요구사항 F607~F609 - 회원가입 및 로그인


![F607-F609_회원가입_및_로그인_회원가입](./docs/F607-F609_회원가입_및_로그인_회원가입.png)

![F607-F609_회원가입_및_로그인_로그인](./docs/F607-F609_회원가입_및_로그인_로그인.png)

### 요구사항 F610 - 사용자 프로필


![F610_사용자_프로필](./docs/F610_사용자_프로필.png)

### 요구사항 F613 - 회원 탈퇴


![F613_회원_탈퇴](./docs/F613_회원_탈퇴.png)

### 요구사항 F615 - 도서 목록 조회


![F615_도서_목록_조회](./docs/F615_도서_목록_조회.png)

### 요구사항 F616 - 도서 등록



![F616_도서_등록](./docs/F616_도서_등록.png)

### 요구사항 F617 - 도서 상세 조회



![F617_도서_상세_조회](./docs/F617_도서_상세_조회.png)

### 요구사항 F618~F619 - 도서 수정 및 삭제



![F618-F619_도서_수정_및_삭제_수정화면](./docs/F618-F619_도서_수정_및_삭제_수정화면.png)

![F618-F619_도서_수정_및_삭제_버튼](./docs/F618-F619_도서_수정_및_삭제_버튼.png)

### 요구사항 F620 - 독서 쓰레드 작성



![F620_독서_쓰레드_작성](./docs/F620_독서_쓰레드_작성.png)

### 요구사항 F621 - 독서 쓰레드 상세 조회


![F621_독서_쓰레드_상세_조회](./docs/F621_독서_쓰레드_상세_조회.png)

### 요구사항 F622~F623 - 독서 쓰레드 수정 및 삭제



![F622-F623_독서_쓰레드_수정_및_삭제_수정화면](./docs/F622-F623_독서_쓰레드_수정_및_삭제_수정화면.png)

![F622-F623_독서_쓰레드_수정_및_삭제_버튼](./docs/F622-F623_독서_쓰레드_수정_및_삭제_버튼.png)



## 느낀점

Django의 ModelForm과 인증 기능을 활용하여 회원 관리부터 도서와 독서 쓰레드까지 하나의 서비스로 연결해 볼 수 있었습니다. 특히 ForeignKey와 ManyToManyField를 직접 사용하면서 1:N 관계와 M:N 관계의 차이를 이해할 수 있어서 좋았습니다.

폼에 없는 작성자 정보를 commit=False로 추가하고, 팔로우와 좋아요를 add()와 remove()로 처리하는 방법을 배웠습니다. 또한 화면에서 버튼을 숨기는 것뿐 아니라 서버에서도 작성자를 확인해야 한다는 점을 알게 되었습니다. 앞으로는 권한 검사와 예외 처리도 더 꼼꼼하게 구현해 보고 싶습니다!!
