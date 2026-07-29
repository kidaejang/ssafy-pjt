
# 01-pjt

## 개요

1. 프로젝트명: AI 기반 도서 분석과 창작 지원 통합 솔루션 서비스
2. 프로젝트 목표: 파일 시스템을 활용하여 수집된 파일 데이터를 생성형 AI를 이용하여 요약하기
3. 진행일자: 2026.07.29
4. 팀원: (광주 1반) 기대상, 김동민

## 구현 내용 (학습한 내용)
1. JSON 파일 활용하기
    1. 파일 경로 설정
        ```
        import json  # JSON 데이터를 처리하기 위한 라이브러리
        from pathlib import Path  # 파일 경로 처리를 위한 라이브러리

        file_path = Path('./data/books_20.json')    # 파일 경로 설정
        ```
    2. 파일 존재 여부 확인
        
        if-else문을 활용하여 파일 존재 여부를 확인해야 오류가 나지 않음

    3. 파일 열기

        ```
        with file_path.open('r', encoding='utf-8') as file:
        data = json.load(file)
        ```

2. 세부 수행 코드 중 어려웠던 내용과 새롭게 배운 내용
    1. problem_A5.py - 출력 코드

        ```
        print("정가 범위 분류:")
        for category, books in price_categories.items():  # 범위별 도서 출력
        # 범위와 도서 제목을 출력하는 코드 (print(f"{category}:", books))
        book = '\n  -'.join(books)
        print(f"{category}:", '\n  -', book)
        ```

        .join() 메서드를 활용하여 리스트를 나눠서 출력할 수 있음을 배웠습니다.

    2. problem_B4.py, problem_B5.py - sorted 함수 key 속성과 lambda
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


## 느낀점

    관통 프로젝트를 하면서 수업에서 배운 것을 활용하면서 더 익숙해지고 또 새로운 것을 배울 수 있었습니다.