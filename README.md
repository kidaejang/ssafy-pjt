# 04-pjt: AI 기반 도서 분석과 창작 지원 통합 솔루션 서비스 (인증 페이지 구현)

## 1. 프로젝트 개요
본 프로젝트는 **Django의 Model, Form, Authentication System**을 활용하여 도서 데이터를 관리(CRUD)하고 사용자 인증 기능을 제공하는 웹 애플리케이션(`ThRead`)을 구축하는 프로젝트입니다.  
더불어 심화 과제로 **커스텀 User 모델 확장(독서 성향 데이터 수집)**, **개인 프로필 페이지**, 그리고 **위키피디아 API 및 생성형 AI(`gpt-5-nano`)를 연동한 작가 정보 자동 생성 기능**까지 모두 구현하였습니다.

### 개발 환경 및 기술 스택
* **언어 및 프레임워크**: Python 3.11, Django 5.2
* **프론트엔드**: HTML5, CSS3, Bootstrap 5.3
* **외부 API 및 라이브러리**:
  * Wikipedia REST API (`requests`)
  * SSAFY GMS API (`openai`, 모델: `gpt-5-nano`)

---

## 2. 주요 구현 기능

### 2.1 프로젝트 공통 및 비기능적 요구사항 (`F401`, `NF401`, `NF402`)
* **공통 레이아웃 (`base.html`)**: Bootstrap 5.3을 적용한 반응형 상단 네비게이션 바를 구성하고, 사용자의 로그인 여부(`request.user.is_authenticated`)에 따라 메뉴(`LOGIN/SIGNUP` vs `CREATE/MY PROFILE/LOGOUT`)가 동적으로 변경되도록 구현하였습니다.
* **유지보수가 용이한 URL 분리 (`NF401`)**: `app_name`과 `name`을 지정하고 템플릿에서 `{% url %}` 태그를 활용하여 URL 변경 시에도 유지보수가 쉽도록 설계하였습니다.
* **HTTP Method 접근 제어 (`NF402`)**: `@require_http_methods`, `@require_POST`, `@require_safe` 데코레이터를 각 view 함수에 적용하여 허용된 HTTP Method로만 요청이 처리되도록 보안을 강화하였습니다.

### 2.2 사용자 인증 및 회원 관리 (`accounts` 앱: `F402`, `F403`, `F406`~`F411`)
* **커스텀 User 모델 (`F402`, `F418`)**: `AbstractUser`를 상속받아 성별(`gender`), 나이(`age`), 주간 평균 독서 시간(`weekly_reading_hours`), 연간 독서량(`annual_reading_amount`), 관심 장르(`interested_genres`) 필드를 확장하였습니다.
* **회원가입 및 다중 선택 Form (`F403`, `F408`, `F418`)**:
  * `CustomUserCreationForm`에서 `MultipleChoiceField`와 `CheckboxSelectMultiple` 위젯을 사용하여 관심 장르를 복수 선택할 수 있도록 구현했습니다.
  * 선택된 장르 리스트를 쉼표(`,`)로 연결(`','.join()`)하여 DB에 저장하고, 가입 완료 즉시 자동 로그인(`auth_login`)이 이루어지도록 처리했습니다.
* **로그인 및 로그아웃 (`F406`, `F407`)**: `AuthenticationForm`을 통한 세션 생성 및 `POST` 요청 기반의 안전한 로그아웃을 구현하였습니다.
* **회원정보 수정 (`F409`, `F418`)**: `CustomUserChangeForm`에서 일반 사용자가 접근하면 안 되는 비밀번호 필드를 숨기고(`password = None`), 기존에 저장된 관심 장르 문자열을 리스트로 분리해 초기 선택값(`initial`)으로 유지되도록 구현하였습니다.
* **비밀번호 변경 (`F411`)**: `PasswordChangeForm`으로 비밀번호를 변경한 직후 `update_session_auth_hash(request, user)`를 호출하여 변경 후 강제 로그아웃되지 않도록 세션을 유지했습니다.
* **개인 프로필 페이지 및 회원탈퇴 (`F410`, `F419`)**: 사용자별 프로필 페이지(`/accounts/profile/<username>/`)에서 독서 성향 및 기본 정보를 확인하고, 해당 페이지 내에서 회원정보 수정 및 `POST` 방식의 회원탈퇴를 수행하도록 연결하였습니다.

### 2.3 도서 관리 및 AI 작가 정보 생성 (`books` 앱: `F404`, `F405`, `F412`~`F417`)
* **도서 모델 및 유효성 검증 (`F404`, `F405`)**:
  * 제목(`title`), 설명(`description`), 회원 리뷰 평점(`customer_review_rank`), 저자(`author`), 작가 정보(`author_info`), 작가 대표작(`author_works`) 필드를 구성했습니다.
  * 평점 필드에 `MinValueValidator(1)`, `MaxValueValidator(10)`와 폼 검증을 이중 적용하여 1~10점 사이의 평점만 등록되도록 제한하였습니다.
* **도서 CRUD (`F412`~`F416`)**:
  * 전체 도서 목록 조회(`index`), 단일 도서 상세 조회(`detail`), 로그인한 사용자만 접근 가능한(`@login_required`) 도서 등록(`create`), 수정(`update`), 삭제(`delete`) 기능을 구현했습니다.
* **생성형 AI 활용 작가 정보 자동 생성 (`F417`)**:
  * 도서 등록 시 입력받은 작가 이름으로 **위키피디아 REST API**를 호출해 요약 정보를 가져옵니다.
  * 위키피디아 정보와 작가명을 바탕으로 **SSAFY GMS API(`gpt-5-nano`)**에 JSON 포맷 응답을 요청하여 대표작(`author_works`)과 작가 소개(`author_info`)를 자동 생성 및 DB에 저장합니다.
  * 도서 상세 페이지 하단에 AI가 생성한 작가 정보와 함께 *"작가 대표작과 작가 정보는 AI가 생성한 정보로, 정확하지 않을 수 있습니다."* 안내 문구를 출력합니다.

---

## 3. 학습 내용 (What I Learned)

1. **Django Custom User 모델과 인증 흐름의 이해**
   * 프로젝트 초기 `migrate` 이전에 `AbstractUser`를 상속받은 커스텀 모델을 정의하고 `AUTH_USER_MODEL = 'accounts.User'`를 설정해야 하는 이유를 배웠습니다.
   * `UserCreationForm`과 `UserChangeForm` 역시 기본 User 모델을 참조하고 있으므로 반드시 커스텀 Form으로 재정의하여 사용해야 함을 익혔습니다.
2. **Form 커스터마이징과 데이터 직렬화 처리**
   * 다중 체크박스(`CheckboxSelectMultiple`)로 입력받은 리스트 형태의 데이터를 단일 `CharField`에 저장하기 위해 `','.join()`으로 직렬화하고, 수정 시 다시 `.split(',')`으로 역직렬화하여 `initial` 데이터로 바인딩하는 과정을 학습했습니다.
3. **웹 보안과 HTTP 상태 관리**
   * 데이터 삭제(`delete`)나 로그아웃(`logout`) 등 상태를 변경하는 요청을 `GET`이 아닌 `POST`로만 제한(`@require_POST`)하고 `csrf_token`을 검증하는 것이 웹 보안(CSRF 방지)에 얼마나 중요한지 체감했습니다.
   * 비밀번호 변경 시 세션 해시가 바뀌어 로그아웃되는 현상을 `update_session_auth_hash`로 해결하는 원리를 이해했습니다.
4. **외부 REST API 및 LLM(생성형 AI) 연동**
   * Python `requests` 모듈과 `openai` 라이브러리를 Django 뷰 로직과 결합하여, 사용자 입력 데이터를 외부 지식(Wikipedia) 및 AI 모델(`gpt-5-nano`)로 확장해 저장하는 파이프라인을 구축해 보았습니다.

---

## 4. 트러블슈팅 및 느낀 점

### 트러블슈팅 (Troubleshooting)
* **이슈 1: `PasswordChangeForm` 인자 전달 순서 오류**
  * **현상**: 비밀번호 변경 페이지에서 폼 제출 시 유효성 검사를 통과하지 못하는 문제가 발생했습니다.
  * **원인 및 해결**: 일반 `ModelForm`과 달리 `PasswordChangeForm`은 첫 번째 인자로 `request.user`를 받고 두 번째 인자로 `request.POST`를 받아야 한다는 점을 확인하고 인자 순서를 수정하여 해결했습니다.
* **이슈 2: 평점 10점 초과 입력 문제**
  * **현상**: `PositiveIntegerField`만 사용했을 때 10점을 넘어가는 숫자가 그대로 등록되었습니다.
  * **해결**: 모델 필드에 `MinValueValidator(1)`와 `MaxValueValidator(10)`를 적용하고, `BookForm`의 NumberInput 위젯 속성(`min`, `max`)과 `clean_customer_review_rank` 메서드를 함께 작성해 프론트엔드와 백엔드 양측에서 검증하도록 개선했습니다.
* **이슈 3: 위키피디아 및 GMS API 연동 시 작가 대표작 미출력 현상**
  * **현상**: 도서 등록 후 상세 페이지에서 `"정보를 가져올 수 없습니다."`가 출력되거나 대표작 항목만 누락되는 현상이 있었습니다.
  * **원인 및 해결**:
    1. 위키피디아 API 요청 시 `User-Agent` 헤더가 없으면 차단(403)되는 문제를 발견해 헤더를 추가했습니다.
    2. GMS API 호출 시 엔드포인트(`base_url="https://gms.ssafy.io/gmsapi/"`)를 명시하고, AI가 반환하는 JSON의 Key 이름이나 자료형(리스트 vs 문자열)이 달라질 수 있는 점을 고려해 프롬프트를 명확히 지시하고 파싱 예외 처리를 보강하여 해결했습니다.

### 느낀 점
단순한 게시판 CRUD를 넘어 실제 웹 서비스의 필수 요소인 회원 인증, 권한 제어, 프로필 관리까지 직접 연결해 보면서 Django의 전체적인 동작 흐름이 머릿속에 명확하게 정리되었습니다. 특히 심화 과제를 통해 다중 선택 폼 데이터를 가공하는 방법과 생성형 AI API를 백엔드 비즈니스 로직에 녹여내는 과정을 경험할 수 있어 매우 유익했습니다. 에러가 발생할 때마다 Traceback과 터미널 로그를 차근차근 분석하며 원인을 찾아낸 경험이 앞으로의 프로젝트에 큰 밑거름이 될 것 같습니다.