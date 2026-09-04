## 개요

1. 프로젝트명: AI 기반 도서 분석과 창작 지원 통합 솔루션 서비스 - 2회차
2. 프로젝트 목표: API 요청을 통한 데이터를 직접 수집하고 생성형 AI를 이용한 데이터 분류, 요약된 내용을 오디오 파일로 변환하기 
3. 진행일자: 2026.09.04
4. 팀원: (광주 1반) 기대상, 김보미

## 구현 내용 (학습한 내용)
1. 학습한 기본 문법 
    1. .env 파일 로드
        ```
        load_dotenv()
        ```
    2. KEY와 URL
        ```
        API.KEY = os.getenv('API_KEY')
        API_URL = "..."
        ```
    3. 응답 요청하기

        ```
        url = API_URL
        params = {
          'TTBKey': API.KEY        # API 키
          'Query': keyword,        # 검색 키워드
          'output': 'js',          # 응답 형식
          'Version': '20131101',   # API 버전
          'MaxResults': max_results
        }

        response = requests.get(url, params=params, timeout=5)
        ```
    4. JSON으로 변환
        ```
        data = response.json()
        ```
    5. 도서 정보 가져오기
        ```
        data['item']
        ```
    6. JSON 파일로 저장
        ```
        with open("저장 경로", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)
        ```

2. 세부 수행 코드 중 어려웠던 내용과 새롭게 배운 내용
    1. MaxResult
        MaxResult 속성을 통해 응답 수를 제한할 수 있는 기능이 있다는 것을 배웠습니다. 

    2. problem_C2.py, problem_B5.py - sorted 함수 key 속성과 lambda
        ```
        latest_books = sorted(books, key = lambda x:x['pubDate'], reverse=True)[:10]
        discounted_books = sorted(books, key=lambda x: calculate_discount_rate(x), reverse=True)
        ```

        sorted 함수 key 속성과 lambda 를 활용하여 정렬하는 것을 배웠습니다. 

    3. problem_B5.py - 할인율 출력 코드

        ```
        print(f"{book['title']} - 할인율: {discount_rate:.2f}%") 
        ```

        :.2f 를 활용한 소수점 자리수(반올림) 표현을 배웠습니다. 

    4. problem_C2.py - JSON 파싱 시 주의점
        ```
        classification = json.loads(f'[{', '.join(list_class)}]')
        ```
        - json.loads()는 JSON 형식의 문자열(str)을 Python 객체로 변환한다.
        - 따라서 ChatCompletion 같은 객체 자체를 json.loads()에 넣으면 안 된다.
        - 객체에서 실제 응답 문자열을 먼저 꺼낸 후 json.loads()에 전달해야 한다.

    5. problem_C2.py
        API 활용(LLM)에 대해 학습했던 것을 응용해볼 수 있었습니다. 


## A그룹 출력
1. A1
    ![A1](./result_img/A1.png) 
2. A2
    ![A2](./result_img/A2.png) 
3. A3
    ![A3](./result_img/A3.png) 
    - book_title.mp3

## B그룹 출력
1. B1
    ![B1](./result_img/B1.png) 
    
2. B2
    ![B2](./result_img/B2.png) 
    - discounted_books.json
      ![B2_1](./result_img/B2_1.png) 
    - regular_priced_books.json

3. B3
    - book_1.mp3
    - ...
    - korean_literature_books.json
      ![B3_1](./result_img/B3_1.png) 

## C그룹 출력
1. C1  
    ![C1](./result_img/C1.png) 
    - ai_top10_books.json
      ![C1_1](./result_img/C1_1.png) 
2. C2
    reading_habits.json
    ![C2](./result_img/C2.png) 


## 느낀점

    지난 관통 프로젝트에서 학습했던 requests 라이브러리를 다시 복습할 수 있어서 좋았습니다. 또한 API 활용을 배워서 향후에 프로젝트에 이용하는 것이 기대됩니다!!
