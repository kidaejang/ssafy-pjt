from datetime import datetime  # 날짜와 시간을 처리하기 위한 라이브러리
import json  # JSON 파일을 처리하기 위한 라이브러리
from pathlib import Path  # 파일 경로를 처리하기 위한 라이브러리
    
# 월별 책 정보 모아보고 평균 가격 계산하기
# 아래에 전체 코드 작성
file_path = Path('./data/books_2000.json')

if file_path.exists():
    with file_path.open('r', encoding= 'utf-8') as file:
        books = json.load(file)

    month_books ={}
    for i in range (1,13):
        month_books[i] = [0, 0]

    for book in books:
        month = int(book['pubDate'][5:7])
        month_books[month] = [((month_books[month][0]*month_books[month][1] + book['priceStandard'])/(month_books[month][1]+1)), month_books[month][1]+1]

    for month in month_books:
        print(f'{month}월: 평균 가격 {month_books[month][0]:.2f}원 (총 {month_books[month][1]}권))')

else:
    print(f"파일이 존재하지 않습니다: {file_path}")






    # 이전 풀이
    # for book in books:
        #     month = int(book['pubDate'][5:7])
        #     price = book['priceStandard']
        #     if month in month_books.keys():
        #         avr_price = (month_books[f'{month}월'][0] * month_books[f'{month}월'][1] + price) / (month_books[f'{month}월'][1] +1)
        #         month_books[f'{month}월'] = [avr_price, month_books[f'{month}월'][1] +1]
        #     else:
        #         month_books[f'{month}월'] = [price, 1]
    
        # month_books = sorted(month_books.keys(), key= lambda x: int)