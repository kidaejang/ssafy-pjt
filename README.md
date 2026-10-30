# 토스증권 커뮤니티 댓글 수집·전처리·증강 시스템

## 개요

1. 프로젝트명: 토스증권 커뮤니티 댓글 수집·전처리·증강 시스템 - 05-pjt
2. 프로젝트 목표: 회사명으로 토스증권 종목을 검색하고, 커뮤니티 댓글을 수집한 뒤 Pandas와 생성형 AI로 전처리·증강하여 웹 화면과 데이터베이스에서 확인하기
3. 진행일자: 2026.10.30 (마이그레이션 및 실행 캡처 기준)
4. 팀원: 기대상, 김수민


## 프로젝트 구조

```text
05-pjt/
├── manage.py
├── requirements.txt
├── README.md
├── docs/                       # 실제 실행 화면 및 DB 캡처
│   ├── img.md                  # 캡처 조건과 결과 설명
│   └── *.png
├── pjt/
│   ├── settings.py             # 앱, DB, 템플릿, 세션 설정
│   ├── urls.py                 # /toss/, /admin/ 연결
│   ├── asgi.py
│   └── wsgi.py
└── toss/
    ├── crawler.py              # 종목 검색 및 댓글 수집
    ├── preprocess.py           # 규칙 기반 정제, LLM 필터링
    ├── llm.py                  # GMS 호출 및 JSON 배열 파싱
    ├── augment.py              # 문장 증강 및 응답 검증
    ├── views.py                # 전체 처리 흐름, 저장 및 조회
    ├── models.py               # Toss 모델
    ├── urls.py                 # /toss/search/ 연결
    ├── templates/base.html     # 검색 및 결과 화면
    ├── migrations/0001_initial.py
    ├── apps.py
    ├── admin.py
    ├── forms.py
    └── tests.py
```




## 구현 내용 (학습한 내용)

1. 학습한 기본 문법

    1. .env 파일 로드

        ```python
        load_dotenv(BASE_DIR.parent / '.env')
        ```

        프로젝트 루트에 있는 `.env` 파일을 불러오는 방법을 배웠습니다.

    2. KEY와 URL 설정

        ```python
        client = OpenAI(
            api_key=os.getenv('GMS_KEY'),
            base_url=os.getenv('GMS_BASE_URL'),
        )
        ```

        `os.getenv()`를 활용해 API 키와 URL을 환경 변수에서 가져왔습니다.

    3. LLM 응답 요청하기

        ```python
        response = client.responses.create(
            model=os.getenv('MODEL'),
            input=prompt,
        )
        return response.output_text
        ```

        프롬프트를 전달하고 응답 객체에서 실제 텍스트를 가져오는 방법을 배웠습니다.

    4. JSON으로 변환하기

        ```python
        data = json.loads(text)
        ```

        `json.loads()`로 JSON 문자열을 Python 객체로 변환했습니다. 응답이 코드블록으로 감싸져 있으면 먼저 정리하고, 변환한 값이 리스트인지 확인하도록 구현했습니다.

2. 세부 수행 코드 중 어려웠던 내용과 새롭게 배운 내용

    1. 회사명 입력과 실제 종목명 확인

        관련 파일: `toss/views.py`, `toss/crawler.py`, `toss/templates/base.html`

        회사명 앞뒤 공백을 제거하고, 빈 문자열이나 50자를 초과한 입력을 검사하도록 구현했습니다. Selenium으로 `/` 단축키를 입력해 검색창을 열고, 회사명과 Enter 키를 전달했습니다. 회사명 일부만 입력해도 토스증권 검색 동작에 따라 선택된 종목으로 이동할 수 있었습니다.

        ```python
        search_input.send_keys(company_name)
        search_input.send_keys(Keys.ENTER)

        parts = driver.current_url.split('/')
        stock_code = parts[parts.index('stocks') + 1]
        ```

        URL을 `split()`으로 나누어 종목 코드를 가져오는 방법을 배웠습니다. 또한 페이지 제목에서 실제 종목명을 가져와, `삼성`으로 검색하더라도 조회한 종목이 `삼성전자`라면 화면과 DB에 `삼성전자`가 사용되도록 구현했습니다.

    2. Selenium을 이용한 동적 댓글 수집

        관련 파일: `toss/crawler.py`

        `WebDriverWait`를 활용해 검색창과 댓글 영역이 나타날 때까지 기다리는 방법을 배웠습니다. 커뮤니티로 이동한 뒤 댓글 본문을 가져오고, 빈 문자열과 중복된 댓글은 제외했습니다.

        ```python
        COMMENT_SELECTOR = "span[style*='--fold-after-lines']"

        for span in driver.find_elements(By.CSS_SELECTOR, COMMENT_SELECTOR):
            text = span.text.strip()
            if text and text not in comments:
                comments.append(text)
        ```

        댓글 목록에는 별도의 스크롤 영역이 있어 해당 영역에 End 키를 보내야 추가 댓글을 가져올 수 있다는 것을 배웠습니다. 최대 20개를 수집하도록 설정했고, 최대 30회 반복하거나 수집 개수가 5회 연속 늘어나지 않으면 종료하도록 했습니다. 스크롤 영역을 찾지 못한 경우에는 현재 수집한 목록을 반환했습니다.

        `finally`에서 `driver.quit()`을 실행하여 브라우저를 종료했습니다. 동적 페이지를 수집할 때에는 로딩 대기, 스크롤 대상, 종료 조건까지 함께 고려해야 한다는 점을 배웠습니다.

    3. Pandas와 정규표현식을 활용한 전처리

        관련 파일: `toss/preprocess.py`

        Pandas와 정규표현식을 활용해 수집한 댓글에 다음 규칙을 순서대로 적용했습니다.

        1. 결측치 처리 - `None`과 앞뒤 공백 제거, 빈 문자열 제외
        2. 특수문자 정리 - 한글 완성형·영문·숫자·공백만 유지
        3. 공백 정리 - 연속 공백과 줄바꿈을 한 칸으로 변환
        4. 내용 조건 검사 - 숫자만 있는 문장, 영문·공백만 있는 문장, `none` 제외
        5. 길이 검사 - 정제 후 길이가 5~76자인 문장만 유지

        ```python
        df['clean'] = df['comment'].apply(
            lambda x: re.sub(r'[^가-힣a-zA-Z0-9\s]', '', x)
        )
        df['clean'] = df['clean'].str.replace(r'\s+', ' ', regex=True).str.strip()

        df['length'] = df['clean'].str.len()
        valid = df['length'].between(5, 76)
        ```

        정규표현식을 이용하면 `ㅋㅋㅋ`처럼 자음만 있는 표현과 이모지도 정리할 수 있다는 것을 배웠습니다. 특수문자를 제거한 뒤 빈 문자열이 된 댓글은 길이 검사에서 제외했습니다. 변경된 내용과 제거된 댓글은 서버 터미널에서 확인할 수 있도록 출력했습니다.

        `between(5, 76)`을 활용해 길이가 5~76자인 댓글만 남겼습니다. 모델에는 IQR 관련 필드가 있지만, 현재 전처리에서는 사분위수 계산 없이 고정된 길이 기준을 사용했습니다.

    4. LLM을 활용한 부적절 댓글 필터링

        관련 파일: `toss/llm.py`, `toss/preprocess.py`, `toss/views.py`

        정제한 댓글에 번호를 붙이고, 부적절한 댓글의 번호만 JSON 배열로 응답하도록 요청했습니다. 웹에서는 `basic` 기준을 사용해 욕설, 혐오, 비방, 선정성, 과도한 비난을 걸러내도록 했습니다. `strict` 기준도 정의되어 있지만 현재 웹에서는 사용하지 않았습니다.

        ```python
        comments_filtered, removed_comments = filter_inappropriate(
            cleaned_comments,
            CRITERIA['basic'],
        )
        ```

        LLM 응답을 사용할 때에는 아래 내용을 확인해야 한다는 것을 배웠습니다.

        - JSON 배열로 해석할 수 있어야 합니다.
        - 모든 항목은 정수이며 실제 댓글 인덱스 범위 안에 있어야 합니다.
        - 중복 번호는 제거하고, 뒤쪽 인덱스부터 삭제하여 인덱스가 밀리지 않도록 합니다.
        - 빈 배열 `[]`는 제거 대상이 없다는 정상 응답으로 처리합니다.

        API 호출이나 응답 검증에 실패하면 `CommentFilterError`를 발생시켜 증강과 DB 저장을 중단하도록 구현했습니다. LLM이 반환한 값도 자료형과 범위를 검사한 뒤 사용해야 한다는 점을 배웠습니다.

    5. 의미를 유지하는 문장 증강과 대응 관계 검증

        관련 파일: `toss/augment.py`

        전처리한 댓글의 의미는 유지하면서 표현을 바꾸도록 LLM에 요청했습니다. 입력과 같은 순서, 같은 개수의 JSON 배열을 요청하고 반환된 문장 수와 각 항목을 검사했습니다.

        ```python
        if len(augmented) != len(comments):
            return []

        if any(not isinstance(text, str) or not text.strip() for text in augmented):
            return []

        return [text.strip() for text in augmented]
        ```

        잘못된 항목만 제거하면 원문과 증강 문장의 인덱스가 달라질 수 있다는 점을 배웠습니다. 그래서 검증에 실패하면 증강 결과 전체를 사용하지 않도록 했습니다. 빈 결과가 반환되면 안내 메시지를 보여주고 원본과 전처리 결과만 저장했습니다. API 호출 자체에서 예외가 발생한 경우에는 공통 예외 처리로 이동하여 저장하지 않도록 했습니다.

        개수와 문자열 형식은 코드로 검증하지만 의미 보존과 순서 일치는 프롬프트로 요청하는 조건이며, 별도의 의미 검증 로직은 없습니다.

    6. Django ORM과 JSONField를 활용한 DB 저장

        관련 파일: `toss/models.py`, `toss/views.py`, `toss/migrations/0001_initial.py`

        ```python
        toss = Toss.objects.create(
            company=actual_company_name,
            comments_raw=comments_raw,
            comments_filtered=comments_filtered,
            comments_augmented=comments_augmented,
        )
        request.session['toss_result_id'] = toss.pk
        ```

        1. `id` - 자동 생성되는 기본 키
        2. `company` - 실제 조회한 종목명, 최대 50자
        3. `comments_raw` - 원본 댓글 목록
        4. `comments_filtered` - 규칙 정제 및 LLM 필터링을 통과한 댓글 목록
        5. `comments_augmented` - 전처리 댓글을 바탕으로 생성한 증강 목록
        6. `created_at` - 저장 시각
        7. `q1`, `q3`, `lower_bound`, `upper_bound` - 현재 처리 흐름에서 값을 저장하지 않는 IQR 관련 필드

        `JSONField(default=list)`를 이용하면 댓글 목록을 DB에 저장할 수 있다는 것을 배웠습니다. 검색할 때마다 새 레코드를 만들고, 마지막 결과의 기본 키를 세션에 저장했습니다.

        POST 요청을 처리한 뒤 리다이렉트하고, GET 요청에서 저장된 결과를 조회하도록 구현했습니다. 이 방식을 활용하면 새로고침할 때 크롤링, LLM 호출, DB 저장이 반복되는 것을 방지할 수 있다는 점을 배웠습니다.

    7. 출처가 표시되는 통합 데이터와 결과 화면

        관련 파일: `toss/views.py`, `toss/templates/base.html`

        원본, 전처리, 증강 목록을 순서대로 합쳐 통합 데이터를 만들었습니다. 통합 목록은 조회할 때 생성하며 별도 DB 필드에는 저장하지 않았습니다. 같은 문장이라도 원본과 전처리 단계에 각각 있으면 모두 포함했습니다.

        1. `raw` - 원본 / 수집한 댓글
        2. `preprocessed` - 전처리 / 정제 및 부적절 표현 필터링을 통과한 댓글
        3. `augmented` - 증강 · 원문 N번 / 전처리 목록의 N번째 문장을 바탕으로 생성한 댓글

        `origin_index`를 이용해 증강 문장이 전처리 목록의 몇 번째 문장에서 만들어졌는지 표시했습니다. 인덱스는 0부터 시작하기 때문에 화면에는 1을 더해 보여주었습니다. `augment.py`의 `merge_with_source()`는 별도 보조 함수이며, 실제 웹 화면의 통합은 `views.py`에서 처리했습니다.

        Bootstrap 그리드를 활용해 화면 크기에 따라 카드 배치가 달라지도록 구현했습니다. 각 목록에는 별도의 스크롤을 넣었습니다. 또한 검색할 때 이전 결과를 숨기고 버튼을 비활성화한 뒤 스피너와 처리 중 문구를 표시해볼 수 있었습니다. 이 문구는 대기 안내이며 실제 단계별 진행률을 나타내는 것은 아닙니다.

    8. 입력 검증과 오류 안내

        1. 브라우저에서 빈 입력으로 검색 - 요청을 차단하고 입력란에 포커스, 기존 결과 유지
        2. 서버에 빈 값 또는 50자 초과 검색어 전달 - 경고 후 검색 화면으로 이동
        3. 종목명 확인 실패 또는 수집 댓글 없음 - 안내 메시지 표시, 저장하지 않음
        4. 전처리 결과가 없음 - 증강 생략, 원본 댓글 저장
        5. 부적절 댓글 필터링 실패 - 증강과 저장 중단, 오류 안내
        6. 증강 결과 형식·개수 검증 실패 - 경고 후 원본과 전처리 결과만 저장
        7. 기타 수집·API·처리 예외 - 서버 로그 기록 및 오류 안내

        새 POST 요청을 받으면 이전 결과의 세션 키를 먼저 제거하도록 했습니다. 브라우저에서 빈 입력을 차단한 경우에는 이전 결과가 유지되지만, 잘못된 입력이 서버까지 전달된 경우에는 이전 결과가 유지되지 않는다는 차이가 있습니다.

## 출력


1. 회사명 입력 화면 — F601

    회사명을 입력하고 검색을 시작하는 초기 화면입니다.

    ![회사명 입력 초기 화면](./docs/01_F601_input.png)

2. 부분 회사명 입력 — F603

    `삼성`처럼 회사명 일부만 입력한 상태입니다. 실행 결과에서는 실제 선택된 종목명인 `삼성전자`가 표시됩니다.

    ![부분 회사명 입력](./docs/02_F603_company_search.png)

3. 처리 중 안내

    검색 버튼이 `처리 중…`으로 바뀌고 댓글 수집 안내와 스피너가 표시됩니다.

    ![댓글 수집 처리 중 화면](./docs/03_processing.png)

4. 전체 실행 결과

    삼성전자 댓글의 처리 단계별 결과를 네 개의 카드로 비교합니다.

    ![전체 댓글 분석 결과](./docs/04_execution_result.png)

5. 원본 댓글 수집 — F604

    커뮤니티에서 수집한 원본 20개를 표시합니다. 원본은 특수문자와 줄바꿈을 포함한 상태로 보관됩니다.

    ![원본 댓글 20개](./docs/05_F604_raw_comments.png)

6. 전처리 결과 — F605

    규칙 기반 정제와 LLM 필터링을 거친 14개 댓글입니다. 원본 대비 6개 감소한 수치는 전체 전처리 과정의 결과이며, 모두 부적절 댓글로 판정되었다는 의미는 아닙니다.

    ![전처리 댓글 14개](./docs/06_F605_preprocessed.png)

7. 문장 증강 결과 — F606

    전처리 댓글 14개에 대응하는 증강 문장 14개를 표시합니다.

    ![증강 댓글 14개](./docs/07_F606_augmented.png)

8. 통합 데이터 — F607

    원본 20개 + 전처리 14개 + 증강 14개를 합친 총 48개입니다. 출처 배지로 처리 단계를 구분합니다. 아래 캡처는 통합 목록 상단의 원본 구간입니다.

    ![통합 댓글 48개](./docs/08_F607_merged.png)

9. 빈 입력 처리 — F601

    빈 입력으로 검색하면 JavaScript가 전송을 막고 입력란으로 포커스를 이동합니다. 기존 검색 결과는 그대로 유지됩니다.

    ![빈 입력 시 포커스 및 결과 유지](./docs/09_F601_empty_input.png)

10. 데이터베이스 저장 결과

    SQLite의 `toss_toss` 테이블에서 실제 종목명과 단계별 댓글 목록, 생성 시각을 확인할 수 있습니다. 현재 사용하지 않는 IQR 관련 필드는 `NULL`로 표시됩니다.

    ![SQLite 댓글 처리 결과 저장](./docs/10_db.png)



## 느낀점

평소 GPT를 사용하면서 웹에서 정보를 찾아 수집하는 모습을 자주 보았는데, 이번 프로젝트에서 크롤링을 직접 구현해본 것이 가장 흥미로웠습니다. Selenium으로 회사명을 검색하고, 페이지를 이동하며 댓글을 수집하는 과정을 직접 만들어보니 웹에서 데이터를 가져오는 방식에 대해 더 잘 이해할 수 있었습니다.

또한 수집한 댓글을 그대로 사용하는 것이 아니라, Pandas와 정규표현식으로 불필요한 문자와 데이터를 정리하고 생성형 AI로 부적절한 댓글을 걸러내는 과정까지 진행해볼 수 있었습니다. 원본과 전처리 결과를 비교하면서 같은 데이터도 어떤 기준으로 정제하느냐에 따라 달라질 수 있다는 점을 배웠습니다.

정제한 댓글을 바탕으로 의미는 유지하면서 표현을 바꾼 문장을 생성하고, 그 결과를 웹 화면과 DB에서 확인할 수 있어서 좋았습니다. 평소 사용하던 기능을 직접 구현하고 데이터 수집부터 정제, 증강까지 연결해본 경험이 인상 깊었고, 앞으로 다른 데이터를 활용한 프로젝트에도 적용해보고 싶습니다!!
