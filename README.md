# 10-pjt : Django 비동기 요청과 응답

도서 커뮤니티 서비스 **ThRead**에 AJAX(axios) 기반 비동기 기능을 구현한 프로젝트입니다.
모든 기능은 페이지 새로고침 없이 JSON 응답으로 화면을 갱신합니다.

## 기술 스택
- Python 3 / Django 5.2.8
- JavaScript, axios
- Bootstrap 5.3

## 실행 방법
```bash
python -m venv venv
source venv/Scripts/activate      # Windows Git Bash
pip install -r requirements.txt

# .env.sample을 복사해 .env를 만들고 GMS_KEY 입력
python manage.py migrate
python manage.py loaddata categories.json books.json
python manage.py runserver
```
- 접속: http://127.0.0.1:8000/books/

## URL 구성

| URL | 역할 |
|---|---|
| `/books/` | 전체 도서 목록 |
| `/books/filter-category/` | 분류별 도서 조회 (JSON) |
| `/books/<book_pk>/thread/<thread_pk>/likes/` | 쓰레드 좋아요 (JSON) |
| `/books/<book_pk>/comment/<thread_pk>/create/` | 댓글 생성 (JSON) |
| `/books/<book_pk>/comment/<comment_pk>/delete/` | 댓글 삭제 (JSON) |
| `/accounts/profile/<username>/` | 프로필 |
| `/accounts/<user_pk>/follow/` | 팔로우 (JSON) |

---

## 기능 요구사항

### F1001. 유저 팔로우
- `accounts/views.py`의 `follow`: 팔로우/언팔로우 토글 후 `is_followed`, `followers_count`, `following_count`를 JSON으로 반환
- 인증된 사용자만 가능하며, 자기 자신은 팔로우할 수 없음
- `profile.html`: 버튼 클릭 시 axios로 요청하고 버튼 문구와 팔로우/팔로워 수를 갱신

| 팔로우 전 | 팔로우 후 |
|---|---|
| ![F1001-1](<image/F1001. 팔로우 기능 (1).png>) | ![F1001-2](<image/F1001. 팔로우 기능 (2).png>) |

### F1002. 쓰레드 좋아요
- `books/views.py`의 `likes`: POST 요청만 허용, 비로그인 시 401 반환
- 좋아요/취소 토글 후 `is_liked`, `likes_count`를 JSON으로 반환
- `thread_detail.html`: 버튼 문구와 좋아요 수를 새로고침 없이 갱신

![F1002](<image/F1002. 좋아요 기능.png>)

### F1003. 쓰레드 댓글 생성 및 삭제
- `create_comment`: 로그인 사용자만 작성 가능, 생성된 댓글 정보(`comment_id`, `content`, `username`)를 JSON으로 반환
- `delete_comment`: 작성자 본인만 삭제 가능, 결과(`is_deleted`)를 JSON으로 반환
- 작성 시 목록에 댓글 추가 및 입력창 초기화, 삭제 시 해당 댓글 제거
- 댓글이 없으면 "작성된 댓글이 없습니다." 문구 표시
- 삭제 버튼은 이벤트 위임으로 처리하여 새로 작성한 댓글도 바로 삭제 가능

| 작성 전 | 작성 후 | 삭제 후 |
|---|---|---|
| ![F1003-1](<image/F1003. 댓글 생성 및 삭제 기능 (1).png>) | ![F1003-2](<image/F1003. 댓글 생성 및 삭제 기능 (2).png>) | ![F1003-3](<image/F1003. 댓글 생성 및 삭제 기능 (3).png>) |

### F1004. 도서 장르 필터링
- `index`: 첫 접속 시 전체 도서와 분류 목록 출력
- `filter_category`: 쿼리 파라미터 `category`로 도서를 필터링해 JSON으로 반환 (값이 없으면 전체)
- `index.html`: 분류 클릭 시 axios로 요청하고 도서 카드 목록을 다시 그림
- 사용자 인증 여부와 관계없이 사용 가능

| 분류 선택 전 | 분류 선택 후 |
|---|---|
| ![F1004-1](<image/F1004. 장르 필터링 (1).png>) | ![F1004-2](<image/F1004. 장르 필터링 (2).png>) |

---

## 느낀 점
- 
