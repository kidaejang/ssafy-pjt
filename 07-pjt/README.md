## 개요

1. 프로젝트명: AI 도서 추천 서비스 - 7회차
2. 프로젝트 목표: Django에서 사용자 입력을 검증하고, FastAPI 프록시를 통해 GMS를 호출하여 도서 추천, 표지 이미지 생성과 분석을 구현하기
3. 진행일자: 2026.11.06
4. 팀원: 기대상, 최준혁

## 시스템 구성

```text
브라우저 → Django 웹 서버(8080) → FastAPI 프록시(8081) → GMS
```

Django는 폼 검증, 결과 저장, 화면 렌더링을 담당합니다. FastAPI는 Pydantic 스키마로 API 요청과 응답의 구조를 정의하고, 환경 변수로 읽은 GMS 키를 사용해 모델 서버를 호출합니다. SQLite에는 추천 요청과 결과를 저장하고, 업로드한 표지 이미지는 Django의 미디어 폴더에 저장합니다.

## 구현 내용 (학습한 내용)

아래의 `recommend/`는 `server/web/recommend/`를, `proxy/`는 `server/proxy/`를 가리킵니다.

1. 학습한 기본 문법

    1. recommend/models.py, forms.py, views.py — 입력 검증 (F701)

        ```python
        request_text = models.TextField(max_length=300)
        ```

        ```python
        form = RecommendationForm(request.POST)
        if form.is_valid():
            form.save()
        ```

        ModelForm의 `Meta.fields`에 `request_text`를 넣어 모델에서 입력 필드를 만들고, `is_valid()`로 빈 값과 300자 초과를 검사했습니다. 폼에 별도로 적은 `CharField(...)`는 필드명에 할당되지 않아 라벨과 위젯 설정이 적용되지 않습니다. 검증을 통과하면 DB에 저장하지만, 뷰가 템플릿에 `saved`를 전달하지 않아 저장 번호와 입력값은 결과 영역에 표시되지 않습니다.

    2. recommend/views.py, proxy/main.py — 텍스트 추천 생성 (F702)

        ```python
        content = ask_gms(request.messages, MODEL_NANO)
        return {"content": content}
        ```

        Django에서는 `form.save(commit=False)`로 추천 객체를 만든 뒤, 추천 지시문을 `developer` 메시지에, 사용자의 요청을 `user` 메시지에 담아 프록시로 보냅니다. FastAPI는 `gpt-5-nano`로 생성한 추천 텍스트를 돌려주고, Django는 이를 `result.content`에 넣어 저장하고 화면에 표시합니다.

    3. recommend/templates/recommend/input_form.html, upload_form.html — 폼 제출과 CSRF

        ```django
        <form method="post" enctype="multipart/form-data" novalidate>
          {% csrf_token %}
          {{ form }}
        ```

        Django 템플릿의 POST 폼에 CSRF 토큰을 넣었습니다. `novalidate`를 사용해 브라우저의 제출 전 검증을 건너뛰고, Django가 반환한 폼 오류를 화면에서 확인했습니다. 표지 업로드 양식에서는 `multipart/form-data`로 파일과 질문을 함께 전송합니다.

2. 세부 수행 코드 중 어려웠던 내용과 새롭게 배운 내용

    1. proxy/main.py — Guardrail과 구조화된 응답 (F703)

        ```python
        result = chat_guardrail(ChatGuardrailRequest(prompt=prompt))
        if result["is_appropriate"] is False:
            raise HTTPException(status_code=403, detail="inappropriate request")
        ```

        텍스트 추천과 이미지 생성은 사용자 프롬프트를, 이미지 분석은 질문 텍스트를 먼저 검사합니다. 모델에 JSON Schema를 전달해 `is_appropriate`를 불리언으로 받고, `json.loads()`로 파싱합니다. 부적절하다고 판단되면 생성이나 분석을 진행하기 전에 403을 반환하고 Django에서 거절 화면을 표시합니다.

    2. proxy/main.py, recommend/views.py — 라우트 결정과 API 흐름 제어 (F704, F708)

        ```python
        data = response.json()
        result.route = data['route']
        image_base64 = ''
        if result.route == '/images/generations':
        ```

        라우트 결정 API는 JSON Schema의 `enum`으로 응답을 `/chat/completions` 또는 `/images/generations`로 제한합니다. 흐름 제어 화면에서는 이 API를 먼저 호출하고, 반환된 경로에 따라 텍스트 추천이나 표지 이미지 생성을 요청합니다. 선택된 API가 Guardrail을 실행한 뒤 결과를 반환하면 Django가 라우트와 추천 기록을 저장하고, 템플릿에서 텍스트 또는 이미지를 표시합니다.

    3. proxy/main.py, recommend/templates/recommend/result_image.html — 이미지 생성과 Base64 (F705)

        ```python
        image_base64 = response.json()["data"][0]["b64_json"]
        return {"image_base64": image_base64}
        ```

        `gpt-image-2`에 1024×1024 크기, 낮은 품질, JPEG 형식으로 생성을 요청합니다. 프록시가 넘긴 Base64 문자열은 Django 템플릿에서 `data:image/jpeg;base64,`로 시작하는 이미지 주소에 넣어 표시합니다.

    4. proxy/main.py, recommend/views.py — 공통 에러 처리 (F706)

        ```python
        if response.status_code != 200:
            print("[GMS 호출 실패]", path, response.status_code, response.text[:200])
            raise HTTPException(status_code=503, detail="model server error")
        ```

        GMS 요청을 `gms_post()`에 모아, 200 이외의 응답이 오면 프록시 터미널에 요청 경로, 상태 코드, 응답 본문의 앞 200자를 남기고 503을 반환합니다. Django는 생성·분석 요청에서 받은 403을 거절 화면으로, 그 밖의 실패 응답을 오류 안내 화면으로 연결합니다. 현재 공통 처리는 HTTP 응답 코드에 적용되며, 연결 실패나 타임아웃 예외를 별도로 처리하는 코드는 남아 있습니다.

    5. recommend/views.py, proxy/main.py — 업로드한 책 표지 분석 (F707)

        ```python
        result.image.open('rb')
        image_base64 = base64.b64encode(result.image.read()).decode('utf-8')
        ```

        Django는 `request.POST`와 `request.FILES`를 함께 폼에 전달하고, 검증한 표지 파일을 `media/uploads/`에 저장합니다. FastAPI는 Base64 이미지와 질문을 각각 `image_url`과 `text`로 구성해 한 메시지로 보냅니다. 결과 화면에서는 업로드한 표지와 함께 모델이 추정한 제목·장르 및 비슷한 책 추천을 확인할 수 있습니다.

## 실행 화면 캡처본

### 요구사항 F701 - 입력 검증

![F701 빈 값 오류](./result_image/f701_blankerror.png)

![F701 300자 제한 확인](./result_image/f701_input300limit.png)

### 요구사항 F702 - 텍스트 추천 생성

![F702 도서 추천 결과](./result_image/f702_text_recommend.png)

### 요구사항 F703 - Guardrail

![F703 부적절한 요청 거절 화면](./result_image/f703_guardrail.png)

### 요구사항 F704 - 라우트 결정

![F704 텍스트 추천 라우트](./result_image/f704_route_chat.png)

![F704 표지 이미지 생성 라우트](./result_image/f704_route_image.png)

### 요구사항 F705 - 이미지 생성

![F705 생성된 표지 이미지](./result_image/f705_cover_image_generated.png)

### 요구사항 F706 - 공통 에러 처리

![F706 Django 오류 안내 화면](./result_image/f706_gms_error.png)

![F706 FastAPI 터미널 로그](./result_image/f706_gms_error_terminal.png)

### 요구사항 F707 - 이미지 분석

![F707 업로드한 표지와 분석 결과](./result_image/f707_image_analysis.png)

### 요구사항 F708 - API 흐름 제어

![F708 텍스트 추천 결과](./result_image/f708_flow_chat.png)

![F708 표지 이미지 생성 결과](./result_image/f708_flow_image.png)

## 느낀점

Django에서 폼을 검증하고 FastAPI에서 모델을 호출하는 구조를 사용하면서, 화면 처리와 외부 API 호출을 어떻게 나눌 수 있는지 배웠습니다. 특히 모델의 응답을 JSON Schema로 제한하면 Guardrail 판단과 라우트 선택처럼 다음 단계에 필요한 값을 코드에서 바로 활용할 수 있다는 점이 인상적이었습니다.

같은 이미지라도 업로드한 표지는 파일로 저장하고, 생성된 표지는 Base64로 화면에 표시하면서 저장 방식의 차이를 이해할 수 있었습니다. 다음에는 검증에 성공한 입력도 화면에서 확인할 수 있도록 하고, 외부 서버가 응답하지 않을 때도 오류 안내가 표시되도록 예외 처리를 보완해 보고 싶습니다.
