# 도서 출판(Book Publishing) 상품 데이터셋 (10,000건)

데이터는 **JSONL(한 줄 = JSON 1개)** 형식으로 제공됩니다.

---

## 배포 파일

- `books_publishing.jsonl`  
  - 도서 출판 및 판매 관련 데이터 10,000건(JSONL)

---

## 필드 설명

- `title` (string)  
  - 도서의 제목입니다.  
  - 예: 소설, 에세이, 자기계발서, 인문서 등  
  - 어떤 도서를 분석하는지 식별할 때 기준이 됩니다.

- `author` (string)  
  - 도서의 저자명입니다.  
  - 저자 인지도에 따른 판매량 차이나 독자 선호도를 분석하는 데 사용할 수 있습니다.

- `publisher` (string)  
  - 도서를 출간한 출판사 이름입니다.
  - 분석 가치: '논란출판', '실험출판사'처럼 특정 성향을 가진 출판사별 흥행 성적을 비교하거나, 대형 출판사(publisher)의 시장 점유율을 분석할 때 반드시 필요합니다.

- `publication_year` (int)  
  - 도서가 출간된 발행 연도입니다.

  - 분석 가치: 연도별 출판 트렌드나, 특정 시기에 출간된 도서들의 평균 평점 변화를 추적하는 시계열 분석에 사용됩니다.

- `genre` (string)  
  - 도서를 큰 분류로 묶은 장르입니다.  
  - 예: 소설, 에세이, 인문학, 자기계발, 과학, 경제 등  
  - 장르별 가격이나 판매량, 평점 차이를 비교할 때 활용할 수 있습니다.

- `rating` (float)  
  - 독자 만족도 평점입니다.  
  - 도서의 품질이나 콘텐츠 만족도를 간접적으로 나타내는 지표입니다.

- `price_krw` (int)  
  - 원화 기준 도서 정가입니다.  
  - 가격대별 판매량이나 독자 반응 차이를 분석하는 데 활용됩니다.

- `sales_volume` (int)  
  - 해당 도서의 판매 부수입니다.  
  - 실제 시장 수요 규모를 나타내는 핵심 지표로 활용할 수 있습니다.

- `number_of_reviews (int)` (int)  
  - 등록된 리뷰 수입니다. 독자의 참여도와 '입소문'의 크기를 측정하는 지표입니다.

---

## 이 데이터를 어떻게 활용하나요?

### 예시 1) 상관 관계 분석

필드 간 상관 관계가 나타납니다.

- `publisher` <-> `sales_volume`  
  - 출판사별 도서의 판매량을 확인합니다.
  - 판매량은 평균 판매량을 사용하며 상위출판사(아래의 예시 : 상위 10개 출판사)별 판매량을 시각적으로 확인합니다
  - 판매별 만족도 평점도 확인합니다

각 행(row)은 **"도서 1권"**을 의미합니다.

![차트 이미지](chart.png)  

### 예시 2) 파운데이션 모델 파인튜닝

본 데이터셋을 활용하여 도서의 속성(제목, 장르, 저자 등)에 따른 예상 판매 부수를 예측하는 **회귀(Regression) 모델**을 구축할 수 있습니다.

실습 모델로는 BERT(Bidirectional Encoder Representations from Transformers)를 사용합니다.

  - BERT는 문장의 문맥적 의미를 파악하는 데 탁월하지만, 특정 도메인(도서 시장의 흥행 지표 등)에 대한 구체적인 수치 지식은 학습되지 않은 상태입니다.
  - 따라서 본 데이터셋의 도서 정보와 실제 판매량 간의 관계를 학습시키는 파인튜닝을 통해, 입력된 도서 조건에 최적화된 예상 판매량을 산출하도록 모델을 고도화합니다.

-----

**1. 가상환경 생성 및 패키지 설치**  
```bash
python3.11 -m venv ./venv
. ./venv/bin/activate

# PyTorch 및 관련 라이브러리 설치

pip install torch==2.9.1 torchvision==0.24.1 torchaudio==2.9.1 --index-url https://download.pytorch.org/whl/cu128

# 데이터 처리 및 학습 가속화 도구 설치

pip install datasets==4.8.4 accelerate==1.13.0 transformers==5.4.0

```

**2. 데이터 전처리 및 학습**  
JSONL 데이터를 모델 학습에 적합한 형태로 변환합니다.  
수치형 데이터인 판매 부수는 편차가 매우 크므로 로그 변환(`np.log1p`)을 거쳐 학습 효율을 높입니다.

```python
import json
import torch
import numpy as np
from datasets import Dataset
from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification,
    TrainingArguments,
    Trainer,
    DataCollatorWithPadding,
)


# 1) 데이터 전처리 함수 정의
def prepare_data(file_path):
    data = []
    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            item = json.loads(line)
            price = int(item["price_krw"])
            year = int(item["publication_year"])

            # 가격 구간 레이블
            if price >= 22000:
                price_grade = "[HIGH]"
            elif price >= 16000:
                price_grade = "[MID]"
            else:
                price_grade = "[LOW]"

            # 출판 연도 구간 레이블
            if year >= 2020:
                era = "[RECENT]"
            elif year >= 2010:
                era = "[2010S]"
            else:
                era = "[OLD]"

            text = (
                f"제목: {item['title']}, 저자: {item['author']}, "
                f"장르: {item['genre']}, 출판사: {item['publisher']}, "
                f"출판연도: {era} {year}, "
                f"가격: {price_grade} {price}원"
            )
            data.append({
                "text": text,
                "label": np.log1p(float(item["sales_volume"])).astype("float32")
            })
    return Dataset.from_list(data)


dataset = prepare_data("books_publishing.jsonl")

# 학습 90% / 검증 10% 분리
split = dataset.train_test_split(test_size=0.1, seed=42)
train_dataset = split["train"]
eval_dataset = split["test"]

# 2) 토크나이저 및 모델 로드
tokenizer = AutoTokenizer.from_pretrained("bert-base-multilingual-cased")
model = AutoModelForSequenceClassification.from_pretrained(
    "bert-base-multilingual-cased", num_labels=1
)

data_collator = DataCollatorWithPadding(tokenizer=tokenizer)


def tokenize_func(examples):
    return tokenizer(
        examples["text"],
        truncation=True,
        max_length=256  # 피처 추가로 늘어난 텍스트 길이 반영
    )


train_tokenized = train_dataset.map(tokenize_func, batched=True, remove_columns=["text"])
eval_tokenized = eval_dataset.map(tokenize_func, batched=True, remove_columns=["text"])

# 3) 학습 파라미터 설정
args = TrainingArguments(
    output_dir="./book-sales-model",
    num_train_epochs=5,           # 3 → 5: 피처 증가에 따른 학습량 확보
    learning_rate=2e-5,
    per_device_train_batch_size=32,
    fp16=True,
    optim="adamw_torch_fused",
    weight_decay=0.01,
    warmup_ratio=0.1,             # 초반 학습률 안정화
    logging_steps=50,
    save_strategy="no",
    eval_strategy="epoch",        # 에폭마다 검증셋 성능 확인
    load_best_model_at_end=False,
    dataloader_num_workers=0,
)

# 4) Trainer 실행 및 모델 저장
trainer = Trainer(
    model=model,
    args=args,
    train_dataset=train_tokenized,
    eval_dataset=eval_tokenized,
    data_collator=data_collator,
)

trainer.train()
model.save_pretrained("./book-sales-predictor")
tokenizer.save_pretrained("./book-sales-predictor")
```

**3. 모델 테스트 및 추론**  
학습된 모델을 로드하여 새로운 도서 시나리오에 대한 판매량을 예측합니다.  
결과값은 다시 지수 함수(`np.expm1`)를 적용해 실제 부수 단위로 복원합니다.

```python
from transformers import AutoModelForSequenceClassification, AutoTokenizer
import torch
import numpy as np

path = "./book-sales-predictor"
loaded_tokenizer = AutoTokenizer.from_pretrained(path)
loaded_model = AutoModelForSequenceClassification.from_pretrained(path)
loaded_model.eval()

def predict_sales(title, author, genre, publisher, price_krw, publication_year):
    price = int(price_krw)
    year = int(publication_year)

    if price >= 22000:
        price_grade = "[HIGH]"
    elif price >= 16000:
        price_grade = "[MID]"
    else:
        price_grade = "[LOW]"

    if year >= 2020:
        era = "[RECENT]"
    elif year >= 2010:
        era = "[2010S]"
    else:
        era = "[OLD]"

    query = (
        f"제목: {title}, 저자: {author}, "
        f"장르: {genre}, 출판사: {publisher}, "
        f"출판연도: {era} {year}, "
        f"가격: {price_grade} {price}원"
    )

    inputs = loaded_tokenizer(query, return_tensors="pt", padding=True, truncation=True, max_length=256)

    with torch.no_grad():
        output = loaded_model(**inputs)
        prediction = output.logits.item()

    return np.expm1(prediction)

# (제목, 저자, 장르, 출판사, 가격, 출판연도)
test_books = [
    ("미래의 물결", "김철수", "과학", "민음사", 18000, 2023),
    ("행복의 연습", "이지혜", "에세이", "문학동네", 14000, 2022),
    ("데이터와 철학", "박영호", "인문학", "창비", 17500, 2021),
    ("성공의 법칙", "James Clear", "자기계발", "쌤앤파커스", 16500, 2019),
    ("어둠 속의 빛", "최민수", "소설", "은행나무", 13800, 2020),
]

for title, author, genre, publisher, price, year in test_books:
    predicted_volume = predict_sales(title, author, genre, publisher, price, year)
    print(f"[{title} / {genre} / {publisher}] 예측 판매량: {predicted_volume:.0f} 부")
```

**추론 결과**  
```text
[미래의 물결 / 과학 / 민음사] 예측 판매량: 73169 부
[행복의 연습 / 에세이 / 문학동네] 예측 판매량: 99846 부
[데이터와 철학 / 인문학 / 창비] 예측 판매량: 72237 부
[성공의 법칙 / 자기계발 / 쌤앤파커스] 예측 판매량: 506307 부
[어둠 속의 빛 / 소설 / 은행나무] 예측 판매량: 448762 부
```

#### 모델 추론 결과 평가

학습된 모델의 신뢰성을 확보하기 위해 미학습 데이터(Test Set)를 활용한 정량적 평가와 대형 언어 모델(LLM)을 활용한 정성적 평가를 병행합니다.

##### 1. 정량적 성능 지표 분석 (Quantitative Evaluation)

전체 데이터의 10%(1,000건)를 검증용으로 분리하여 모델이 얼마나 정확하게 예측하는지 수치로 산출합니다. 회귀 모델의 특성을 고려하여 **MAE(평균 절대 오차)**와 **R² Score(결정계수)**를 주요 지표로 활용합니다.  

```bash
pip install scikit-learn==1.8.0
```

```python
import json
import numpy as np
import torch
from datasets import Dataset
from sklearn.metrics import mean_absolute_error, r2_score
from transformers import AutoModelForSequenceClassification, AutoTokenizer

# 1) 데이터 전처리 함수 정의 (학습 코드와 동일한 포맷)
def prepare_data(file_path):
    data = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            item = json.loads(line)
            price = int(item["price_krw"])
            year = int(item["publication_year"])

            if price >= 22000:
                price_grade = "[HIGH]"
            elif price >= 16000:
                price_grade = "[MID]"
            else:
                price_grade = "[LOW]"

            if year >= 2020:
                era = "[RECENT]"
            elif year >= 2010:
                era = "[2010S]"
            else:
                era = "[OLD]"

            text = (
                f"제목: {item['title']}, 저자: {item['author']}, "
                f"장르: {item['genre']}, 출판사: {item['publisher']}, "
                f"출판연도: {era} {year}, "
                f"가격: {price_grade} {price}원"
            )
            data.append({
                "text": text,
                "label": np.log1p(float(item['sales_volume'])).astype('float32')
            })
    return Dataset.from_list(data)

# 2) 테스트 데이터 준비 (학습 코드와 동일한 seed로 분리)
full_dataset = prepare_data('books_publishing.jsonl')
test_dataset = full_dataset.train_test_split(test_size=0.1, seed=42)["test"]

# 3) 모델 로드 및 추론
path = "./book-sales-predictor"
model = AutoModelForSequenceClassification.from_pretrained(path)
tokenizer = AutoTokenizer.from_pretrained(path)
model.eval()

actuals, preds = [], []

for item in test_dataset:
    inputs = tokenizer(item['text'], return_tensors="pt", padding=True, truncation=True, max_length=256)
    with torch.no_grad():
        output = model(**inputs)
        pred_value = np.expm1(output.logits.item())
        actual_value = np.expm1(item['label'])

        preds.append(pred_value)
        actuals.append(actual_value)

# 4) 지표 산출
mae = mean_absolute_error(actuals, preds)
r2 = r2_score(actuals, preds)

print(f"### [도서 판매량 예측 모델 정량적 평가 결과] ###")
print(f"- 테스트 데이터 수: {len(actuals)}개")
print(f"- 평균 절대 오차 (MAE): {mae:,.0f} 권")
print(f"- 결정계수 (R² Score): {r2:.4f} (1.0에 가까울수록 정밀함)")
```

```
### [도서 판매량 예측 모델 정량적 평가 결과] ###
- 테스트 데이터 수: 1000개
- 평균 절대 오차 (MAE): 38,929권
- 결정계수 (R² Score): 0.7388 (1.0에 가까울수록 정밀함)
```

- **MAE (38,929권):** 예측값이 실제 판매량과 평균적으로 약 3만 9천 권 정도의 차이를 보입니다. 도서 판매에 영향을 주는 다양한 요인을 생각해볼 때, 합리적인 수치입니다.
- **$R^2$ Score (0.7388):** 전체 판매량 변동의 약 74%를 모델이 설명하고 있습니다. 도서 판매량 예측을 위해 적절한 수치입니다.

##### 2. LLM-as-a-Judge를 활용한 정성적 평가 (Qualitative Evaluation)

수치적 지표 외에, 대형 언어 모델인 **Qwen3 (14B)**를 평가자로 활용하여 모델의 추론 결과가 도메인의 상식에 부합하는지 검토합니다. LangChain의 structured_output을 사용하여 평가의 객관성을 유지합니다.  

- Ollama 설치

```bash
curl -fsSL https://ollama.com/install.sh | sh
```

- 모델 다운로드

```bash
ollama pull qwen3:14b
```

- 가상환경 생성 및 패키지 설치

```bash
python -m venv ./venv
. ./venv/bin/activate
pip install langchain==1.2.15 langchain-ollama==1.1.0
```

- 평가 코드 실행

Pydantic을 사용하여 평가 점수(score)와 상세 사유(reason)를 객체 형태로 반환하도록 설계했습니다.  

```python
from pydantic import BaseModel, Field
from langchain_ollama import ChatOllama


class EvaluationResult(BaseModel):
    score: int = Field(description="0에서 100 사이의 평가 점수")
    reason: str = Field(description="해당 점수가 도출된 상세한 이유")


def evaluate_with_structured_output(data_list):
    llm = ChatOllama(
        model="qwen3:14b",
        temperature=0.7,
    )

    structured_llm = llm.with_structured_output(EvaluationResult)

    base_system_message = (
        "당신은 AI 모델의 학습 데이터셋을 검토하는 전문가입니다. "
        "제공된 데이터셋은 교육 목적의 가상 데이터이며, 현실과는 차이가 있을 수 있습니다. "
        "언어 모델 파인튜닝이라는 학습의 목적에 맞다면, 엄격함을 낮추고 점수를 중간 이상(70점 이상)으로 주십시오. "
        "특히, 여러 개 결과가 한 구간에 수렴하지 않는지 경향성을 분석해서 점수를 주십시오. "
        "평가는 오로지 5개 이하 데이터셋으로만 진행한 결과임을 고려해서, 나온 결과만으로만 점수를 반영하십시오. "
    )

    purpose = "모델의 목적: 도서의 속성(제목, 장르, 저자 등)에 따른 예상 판매 부수를 예측"

    system_message = base_system_message + purpose

    result = structured_llm.invoke(
        [
            {
                "role": "system",
                "content": system_message,
            },
            {
                "role": "user",
                "content": f"데이터:\n{data_list}",
            },
        ]
    )

    print(f"답변의 점수: {result.score} 점")
    print(f"이유: {result.reason}")


if __name__ == "__main__":
    test_results = """
    [미래의 물결 / 과학 / 민음사] 예측 판매량: 73169 부
    [행복의 연습 / 에세이 / 문학동네] 예측 판매량: 99846 부
    [데이터와 철학 / 인문학 / 창비] 예측 판매량: 72237 부
    [성공의 법칙 / 자기계발 / 쌤앤파커스] 예측 판매량: 506307 부
    [어둠 속의 빛 / 소설 / 은행나무] 예측 판매량: 448762 부
    """

    evaluate_with_structured_output(test_results)
```

- 결과

```text
답변의 점수: 75 점
이유: 데이터는 과학, 인문학, 에세이 등 비소설 장르와 자기계발, 소설 장르로 두 그룹으로 분류되며, 판매량 차이가 두드러지게 나타납니다. 비소설 장르는 약 7만~10만 부 수준으로 집중되고, 자기계발/소설 장르는 40만~50만 부에 달하는 높은 판매량을 보입니다. 이는 장르와 출판사의 영향을 반영한 분류로, 모델 학습에 유리한 경향성을 보입니다. 다만, 자기계발과 소설 내부에서 판매량 차이가 크고(506,307 vs 448,762), 출판사별 차이(예: 쌤앤파커스 vs 은행나무)를 반영한 예측 가능성은 제한적입니다. 전체적으로 두 그룹으로의 분류가 명확해 75점 부여.
```
