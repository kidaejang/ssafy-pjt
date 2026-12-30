# 08-pjt

# [구현 내용]

이번 프로젝트에서는 기능 정의서에 명시된 F801~F814 기능을 순차적으로 구현하였습니다.

Django 프로젝트(`mypjt`)와 앱(`books`)을 생성한 후, 제공된 Fixture(`categories.json`, `books.json`, `threads.json`, `comments.json`)를 불러와 초기 데이터를 구성하고, Django REST Framework를 활용하여 Model, Serializer, View 함수를 구현하는 방식으로 진행하였습니다.

# 1. 기능 구현

## 01. F801 - 프로젝트 구성

프로젝트 이름은 `mypjt`, 앱 이름은 `books`로 생성하였습니다.

Django REST Framework를 `INSTALLED_APPS`에 등록하고, `/api/v1/` 경로 아래에서 books 앱의 URL을 사용하도록 구성하였습니다.

## 02. F802 ~ F805 - Model 구현

Category, Book, Thread, Comment 클래스를 구현하였습니다.

각 Model은 N:1 관계로 연결하였습니다. Book은 Category, Thread는 Book, Comment는 Thread를 참조하며, 상위 데이터를 삭제하면 하위 데이터도 함께 삭제되도록 `CASCADE`를 사용하였습니다.

Model 작성 후 Migration을 진행하고, 관계 순서에 맞춰 `categories → books → threads → comments` 순서로 Fixture를 불러왔습니다.

```bash
python manage.py loaddata categories books threads comments
```

## 03. F806 - Serializer 구현

요구사항별로 필요한 데이터가 다르기 때문에 용도에 맞는 Serializer를 나누어 구현하였습니다.

- `CategorySerializer`: 카테고리 id, 이름
- `BookListSerializer`: 도서 id, 제목, 작가, isbn, 커버 이미지
- `BookDetailSerializer`: 도서 전체 정보 + 카테고리, 게시글 목록, 총 게시글 개수
- `ThreadListSerializer`: 게시글 id, 제목 + 대상 도서 제목
- `ThreadSerializer`: 게시글 생성, 수정, 상세 조회 (도서, 댓글 목록, 댓글 개수 포함)
- `CommentSerializer`: 댓글 생성, 수정, 조회 (게시글 제목 포함)

## 04. F807 - category_list

전체 카테고리 목록을 조회하는 API를 구현하였습니다. GET 요청에 대해서만 동작합니다.

`GET /api/v1/categories/`

<details>
<summary>결과 이미지</summary>

![F807](./capture/F807.jpg)

</details>

## 05. F808 - book_list

전체 도서 목록을 조회하는 API를 구현하였습니다. 각 도서의 id, 제목, 작가, isbn, 커버 이미지를 반환합니다.

`GET /api/v1/books/`

<details>
<summary>결과 이미지</summary>

![F808](./capture/F808.jpg)

</details>

## 06. F809 - book_detail

단일 도서 정보를 조회하는 API를 구현하였습니다.

도서 데이터와 함께 카테고리, 해당 도서에 작성된 게시글 목록(id, 제목, 내용, 독서일), 총 게시글 개수를 함께 반환합니다.

`GET /api/v1/books/<book_pk>/`

<details>
<summary>결과 이미지</summary>

![F809](./capture/F809.jpg)

</details>

## 07. F810 - thread_list

전체 게시글 목록을 조회하는 API를 구현하였습니다. 게시글의 id, 제목과 함께 대상 도서의 제목을 반환합니다.

`GET /api/v1/threads/`

<details>
<summary>결과 이미지</summary>

![F810](./capture/F810.jpg)

</details>

## 08. F811 - thread_detail

단일 게시글을 request method에 따라 조회, 수정, 삭제하는 API를 구현하였습니다.

- GET: 게시글 데이터와 함께 대상 도서, 댓글 목록, 댓글 개수 반환
- PUT: 유효한 데이터인 경우 게시글 수정
- DELETE: 게시글 삭제 (204 응답)

`GET, PUT, DELETE /api/v1/threads/<thread_pk>/`

<details>
<summary>결과 이미지</summary>

![F811](./capture/F811_GET.jpg)
![F811](./capture/F811_PUT.jpg)
![F811](./capture/F811_DELETE.jpg)

</details>

## 09. F812 - create_thread

제목, 내용, 독서일을 전달받아 새로운 게시글을 생성하는 API를 구현하였습니다.

게시글을 작성할 도서는 URL로 판별하도록 하여, 도서의 하위 리소스로 게시글을 생성하는 형태로 설계하였습니다. 유효하지 않은 데이터는 400 응답을 반환하며, POST 외의 method는 405 응답을 반환합니다.

`POST /api/v1/books/<book_pk>/threads/`

<details>
<summary>결과 이미지</summary>

![F812](./capture/F812.jpg)

</details>

## 10. F813 - create_comment

내용을 전달받아 새로운 댓글을 생성하는 API를 구현하였습니다.

대상 게시글은 URL로 판별하며, 유효하지 않은 데이터는 400 응답을, POST 외의 method는 405 응답을 반환합니다.

`POST /api/v1/threads/<thread_pk>/comments/`

<details>
<summary>결과 이미지</summary>

![F813](./capture/F813.jpg)

</details>

## 11. F814 - comment_detail

단일 댓글을 request method에 따라 조회, 수정, 삭제하는 API를 구현하였습니다.

GET 요청 시 댓글 데이터와 함께 대상 게시글의 제목을 반환합니다.

`GET, PUT, DELETE /api/v1/comments/<comment_pk>/`

<details>
<summary>결과 이미지</summary>

![F814](./capture/F814_GET.jpg)
![F814](./capture/F814_PUT.jpg)
![F814](./capture/F814_DELETE.jpg)

</details>

# 2. URL 정리

| URL | Method | View |
|---|---|---|
| `/api/v1/categories/` | GET | category_list |
| `/api/v1/books/` | GET | book_list |
| `/api/v1/books/<book_pk>/` | GET | book_detail |
| `/api/v1/books/<book_pk>/threads/` | POST | create_thread |
| `/api/v1/threads/` | GET | thread_list |
| `/api/v1/threads/<thread_pk>/` | GET, PUT, DELETE | thread_detail |
| `/api/v1/threads/<thread_pk>/comments/` | POST | create_comment |
| `/api/v1/comments/<comment_pk>/` | GET, PUT, DELETE | comment_detail |

# 3. Git 관리 (NF801)

## 브랜치 운영 원칙

(팀에서 정한 브랜치 생성 원칙과 각 브랜치의 용도를 작성)

## 커밋 원칙

(팀에서 정한 커밋 메시지 규칙과 커밋 시점을 작성)

## 커밋 내역

(GitLab 커밋 내역 스크린샷 첨부)

# 느낀 점

1. 같은 데이터라도 목록, 상세, 생성 등 용도에 따라 필요한 필드가 다르다는 것을 알게 되었고, Serializer를 용도별로 나누어 설계하는 것이 중요하다고 느꼈습니다.
2. URL에 상위 리소스를 포함시키는 방식(`/books/1/threads/`)으로 RESTful 설계를 해보면서, 요청 대상이 URL만으로 드러나도록 하는 것이 사용성에 도움이 된다고 느꼈습니다.
3. `@api_view`에 허용할 method를 지정하는 것만으로 405 응답이 처리되어, 프레임워크가 제공하는 기능을 활용하면 코드가 간결해진다는 것을 경험하였습니다.

# 새로 배운 것들

1. Django REST Framework의 `@api_view`, `Serializer`를 활용한 API 구성
2. HTTP request method(GET, POST, PUT, DELETE)와 response status code(200, 201, 204, 400, 404, 405)의 의미
3. N:1 관계 Model 설계와 `related_name`을 활용한 역참조
4. Serializer의 `source`, `read_only`를 활용한 관련 데이터 포함
5. Fixture를 활용한 초기 데이터 적재와 관계에 따른 로드 순서
