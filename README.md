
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

    4. problem_C1.py - 딕셔너리 키 설정
        ```
        month_books ={}
        for i in range (1,13):
            month_books[i] = [0, 0]
        ```

        - 비교 코드 (problem_B2.py)
            ```
            publisher_counts = {}  # 출판사별 도서 수를 저장할 딕셔너리
            for book in books:   # 출판사별로 도서 수를 집계하는 코드
                publisher_name = book['publisher']
                if publisher_name in publisher_counts.keys():
                    publisher_counts[publisher_name] = publisher_counts[publisher_name] + 1
                else:
                    publisher_counts[publisher_name] = 1
            ```

        딕셔너리의 키를 설정할 때
        problem_B2.py ->  key 값이 매우 많고 어떤 값이 있는지 일일이 확인하기 어려운 경우
        이런 경우에는 딕셔너리의 반복문을 돌면서 key 값이 있는 경우와 없는 경우로 조건을 나눠 코드를 작성할 수 있었습니다.
        problem_C1.py -> key 값이 달(1~12) 로, 명확한 범위를 알 수 있는 경우
        range()함수를 활용해서 간단하게 표현할 수 있음을 배웠습니다. 

    5. problem_C2.py - 딕셔너리 생성
        ```
        category_books_dict = {}
        for book in books:
            Id = book["categoryId"]
            Name = book["categoryName"]
            if Id not in category_books_dict.keys():
                category_books_dict[Id] = {'name': Name,'books': []}   
            
        category_books_dict[Id]['books'].append({
                'title': book['title'],
                'author':book['author'],
                'publisher':book['publisher'],
                'pubDate':book['pubDate'],
                'isbn': book['isbn'],
                'price':book['priceStandard']
            })
        ```
        딕셔너리에서의 기본부를 생성한 후 그 딕셔너리 안의 리스트에 값을 더하는 방식으로 표현할 수 있음을 배웠습니다.


## C그룹 출력
1. C1
    
    ![c1 출력](image.png) 

2. C2 

    ![c2 출력](image-1.png)

## 느낀점

    관통 프로젝트를 하면서 수업에서 배운 것을 활용하면서 더 익숙해지고 또 새로운 것을 배울 수 있었습니다.