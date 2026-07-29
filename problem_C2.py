import json  # JSON 파일을 처리하기 위한 라이브러리
from pathlib import Path  # 파일 경로를 처리하기 위한 라이브러리

# 카테고리 데이터를 뽑아 JSON파일로 만들기
# 아래에 생성형 AI를 활용한 코드 작성
file_path = Path('./data/books_2000.json')

if file_path.exists():
    with file_path.open('r', encoding='utf-8') as file:
        books = json.load(file)

    category_books_dict = {}
    for book in books:
        Id = book["categoryId"]
        Name = book["categoryName"]
        if Id in category_books_dict.keys():
            if Name in category_books_dict[Id].keys():
                for dict in category_books_dict[Id]:
                    if Name == dict['name']:
                        category_books_dict[Id]['books'] = {'title': book['title'],
                                                            'author':book['author'],
                                                            'publisher':book['publisher'],
                                                            'pubDate':book['pubDate'],
                                                            'isbn': book['isbn'],
                                                            'price':book['priceStandard']
                                                            }
            else:
                category_books_dict[Id] = {'name':Name,
                                           'books':{'title': book['title'],
                                                    'author':book['author'],
                                                    'publisher':book['publisher'],
                                                    'pubDate':book['pubDate'],
                                                    'isbn': book['isbn'],
                                                    'price':book['priceStandard']
                                                    }}
        else:
            category_books_dict[Id] = {'name':Name,
                                       'books':{'title': book['title'],
                                                'author':book['author'],
                                                'publisher':book['publisher'],
                                                'pubDate':book['pubDate'],
                                                'isbn': book['isbn'],
                                                'price':book['priceStandard']
                                                }}

    
    with open("category_books.json", "w", encoding="utf-8") as f:
        json.dump(category_books_dict, f, ensure_ascii=False, indent=4)
    
    print("JSON 파일이 생성되었습니다: category_books.json")

else:
    print(f"파일이 존재하지 않습니다: {file_path}")



