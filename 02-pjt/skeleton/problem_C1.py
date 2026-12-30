import os
import requests
import json
from pathlib import Path
from dotenv import load_dotenv
from pprint import pprint

# 1. [ 환경 변수 로드 ]
load_dotenv()  # .env 파일을 읽어 환경 변수로 설정합니다.

MY_TTBKEY = os.getenv('MY_TTBKEY')
ALADIN_SEARCH_URL = 'https://www.aladin.co.kr/ttb/api/ItemSearch.aspx'


# 2. [ 최대 100개까지 주제별 도서 데이터를 가져오는 함수 정의 ]
def fetch_books_by_topic(topic, max_results=100):
    url = ALADIN_SEARCH_URL
    
    params = {
        "ttbkey": MY_TTBKEY,
        "Query": topic,
        "output": "js",
        "Version": "20131101",
        "MaxResults": max_results
    }
    
    response = requests.get(url, params=params, timeout=5)
    data = response.json()

    return data['item']



# 3. '인공지능' 도서 데이터를 처리하는 함수 정의
def process_ai_books():
    # 3.1 [ '인공지능' 관련 도서 검색 ]
    # fetch_books_by_topic()을 호출하여 '인공지능' 관련 도서를 100개 수집합니다.
      
    ai_books = fetch_books_by_topic('인공지능')
    # 3.2 [ 수집된 데이터에서 가격 정보가 있는 책 필터링 및 가격순 정렬 ]
    book_list = []
    for book in ai_books:
        if book['priceStandard']:
            book_list.append(book)

    result = sorted(book_list, key=lambda x: x['priceStandard'], reverse=True)

    # 3.3 [ 상위 10개 도서 선택 ]
    prices_10 = result[0:10]

    # 3.4 [ 상위 10개 도서 정보 출력 ]
    for i, book in enumerate(prices_10, 1):
        print(f"{i}. 제목: {book['title']}, 가격: {book['priceStandard']}원")

    # 3.5 [ JSON 파일로 저장할 데이터 준비 ]
    # output/ai_top10_books.json 파일로 저장
    with open("output/ai_top10_books.json", "w", encoding="utf-8") as f:
        json.dump([{"제목": i['title'], "저자": i['author']} for i in prices_10], f, ensure_ascii=False, indent=4)

    # 3.6 [ 완료 메시지를 출력 ]
    if os.path.exists("output/ai_top10_books.json"):
        print("'ai_top10_books.json' 파일이 생성되었습니다.")

# 함수 실행
if __name__ == '__main__':
    process_ai_books()
