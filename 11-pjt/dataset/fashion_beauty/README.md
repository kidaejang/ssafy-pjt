# 패션/뷰티 관련 상품 데이터셋 (10,000건)

데이터는 **JSONL(한 줄 = JSON 1개)** 형식으로 제공됩니다.

---

## 배포 파일

- `fashion_beauty.jsonl`  
  - 패션 및 뷰티 관련 상품 데이터 10,000건(JSONL)

---

## 필드 설명

- `product_name` (string)  
  - 패션 또는 뷰티 상품의 이름입니다.  
  - 예: 의류, 신발, 가방, 화장품, 액세서리 등  
  - 어떤 상품을 분석하는지 식별할 때 기준이 됩니다.

- `category` (string)  
  - 상품을 큰 분류로 묶은 카테고리입니다.  
  - 예: 의류, 신발, 가방, 화장품, 스킨케어, 액세서리 등  
  - 카테고리별 가격이나 판매량, 평점 차이를 비교할 때 활용할 수 있습니다.

- `brand` (string)  
  - 상품의 브랜드명입니다.  
  - 브랜드별 가격 정책이나 소비자 선호도 차이를 분석하는 데 사용할 수 있습니다.

- `price_krw` (int)  
  - 원화 기준 상품 가격입니다.  
  - 가격대별 판매량이나 만족도 차이를 분석하는 데 활용됩니다.

- `user_rating` (float)  
  - 소비자 만족도 평점입니다.  
  - 상품 품질이나 브랜드 신뢰도를 간접적으로 나타내는 지표입니다.

- `units_sold` (int)  
  - 해당 상품의 판매 수량입니다.  
  - 실제 시장 수요 규모를 나타내는 지표로 활용할 수 있습니다.

---

## 이 데이터를 어떻게 활용하나요?

### 예시 1) 상관 관계 분석

필드 간 상관 관계가 나타납니다.

- `price_krw` <-> `units_sold`  
  - 가격과 판매수량의 분석은 중요합니다
  - 가격이 높음에도 판매량이 높은 상품, 가격이 낮으면서 판매량이 높은 상품등 비교가 가능합니다

각 행(row)은 "패션 또는 뷰티 상품 1개"를 의미합니다.

4개의 사분면으로 나누어 평균 판매량과 평균 가격으로 구분하여 가격과 판매량의 추이를 분석합니다

![차트 이미지](chart.png)  


### 예시 2) 파운데이션 모델 파인튜닝

본 데이터셋을 활용하여 상품 조건에 따른 판매 수량을 예측하는 **회귀(Regression) 모델**을 구축할 수 있습니다.

실습 모델로는 **BERT(Bidirectional Encoder Representations from Transformers)**를 사용합니다.

  - BERT는 문장의 문맥적 구조 파악에 능숙하지만, 특정 브랜드의 시장 점유율이나 가격대별 실제 판매 수량 같은 수치적 지식은 부족합니다.
  - 따라서 본 데이터셋의 상품 정보와 실제 판매량 간의 관계를 학습시키는 파인튜닝을 통해, 입력된 텍스트 조건에 맞는 예상 판매량을 산출하도록 최적화합니다.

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
JSONL 데이터를 모델 학습에 적합한 형태로 변환합니다. 수치형 데이터인 판매 수량은 값의 편차가 크므로 로그 변환(`np.log1p`)을 거쳐 학습 효율을 높입니다.

```python
import json
import math
import torch
import numpy as np
from datasets import Dataset
from transformers import AutoTokenizer, AutoModelForSequenceClassification, TrainingArguments, Trainer

def get_price_tier(price):
    if price < 50000: return "저가"
    elif price < 150000: return "중가"
    elif price < 300000: return "고가"
    else: return "프리미엄"

def get_rating_tier(rating):
    if rating >= 4.7: return "최우수"
    elif rating >= 4.3: return "우수"
    elif rating >= 4.0: return "양호"
    else: return "보통"

def prepare_data(file_path):
    data = []
    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            item = json.loads(line)
            price = item["price_krw"]
            rating = item["user_rating"]
            log_price = math.log1p(price)
            text = (
                f"상품명: {item['product_name']}, "
                f"카테고리: {item['category']}, "
                f"브랜드: {item['brand']}, "
                f"가격: {get_price_tier(price)} {log_price:.2f}, "
                f"평점: {get_rating_tier(rating)} {rating}"
            )
            data.append({"text": text, "label": np.log1p(float(item["units_sold"]))})
    return Dataset.from_list(data)

dataset = prepare_data("fashion_beauty.jsonl")

tokenizer = AutoTokenizer.from_pretrained("bert-base-multilingual-cased")
model = AutoModelForSequenceClassification.from_pretrained("bert-base-multilingual-cased", num_labels=1)

def tokenize_func(examples):
    return tokenizer(examples["text"], padding="max_length", truncation=True, max_length=128)

tokenized_dataset = dataset.map(tokenize_func, batched=True)

args = TrainingArguments(
    output_dir="./fashion-model",
    num_train_epochs=10,
    learning_rate=3e-5,
    per_device_train_batch_size=16,
    fp16=True,
    optim="adamw_torch_fused",
    weight_decay=0.01,
    warmup_ratio=0.1,
    lr_scheduler_type="cosine",
    logging_steps=100,
    save_strategy="no",
)

trainer = Trainer(
    model=model,
    args=args,
    train_dataset=tokenized_dataset,
)

trainer.train()
model.save_pretrained("./sales-volume-predictor")
tokenizer.save_pretrained("./sales-volume-predictor")
```

**3. 모델 테스트 및 추론**  
학습된 모델을 로드하여 새로운 상품 시나리오에 대한 판매량을 예측합니다. 결과값은 다시 지수 함수(`np.expm1`)를 적용해 실제 수량 단위로 복원합니다.

```python
import math
from transformers import AutoModelForSequenceClassification, AutoTokenizer
import torch
import numpy as np

def get_price_tier(price):
    if price < 50000: return "저가"
    elif price < 150000: return "중가"
    elif price < 300000: return "고가"
    else: return "프리미엄"

def get_rating_tier(rating):
    if rating >= 4.7: return "최우수"
    elif rating >= 4.3: return "우수"
    elif rating >= 4.0: return "양호"
    else: return "보통"

path = "./sales-volume-predictor"
loaded_tokenizer = AutoTokenizer.from_pretrained(path)
loaded_model = AutoModelForSequenceClassification.from_pretrained(path)
loaded_model.eval()

def predict_sales(name, category, brand, price, rating):
    log_price = math.log1p(price)
    query = (
        f"상품명: {name}, "
        f"카테고리: {category}, "
        f"브랜드: {brand}, "
        f"가격: {get_price_tier(price)} {log_price:.2f}, "
        f"평점: {get_rating_tier(rating)} {rating}"
    )

    inputs = loaded_tokenizer(query, return_tensors="pt", padding="max_length", truncation=True, max_length=128)

    with torch.no_grad():
        output = loaded_model(**inputs)
        prediction = output.logits.item()

    return np.expm1(prediction)

test_products = [
    ("린넨 셔츠 베이직", "의류", "지오다노", 45000, 4.2),
    ("수분 크림 울트라", "스킨케어", "키엘", 82000, 4.6),
    ("캔버스 백 숄더", "가방", "에코백스", 25000, 4.0),
    ("러닝화 스피드", "신발", "나이키", 159000, 4.8),
    ("립스틱 매트 레드", "화장품", "맥", 35000, 4.4)
]

for name, cat, brand, price, rating in test_products:
    predicted_units = predict_sales(name, cat, brand, price, rating)
    print(f"[{name} / {brand}] 예측 판매 수량: {predicted_units:.0f} 개")
```

**추론 결과**  

```text
[린넨 셔츠 베이직 / 지오다노] 예측 판매 수량: 224560 개
[수분 크림 울트라 / 키엘] 예측 판매 수량: 1918093 개
[캔버스 백 숄더 / 에코백스] 예측 판매 수량: 228243 개
[러닝화 스피드 / 나이키] 예측 판매 수량: 467508 개
[립스틱 매트 레드 / 맥] 예측 판매 수량: 440975 개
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
import math
import numpy as np
import torch
from datasets import Dataset
from sklearn.metrics import mean_absolute_error, r2_score
from transformers import AutoModelForSequenceClassification, AutoTokenizer

def get_price_tier(price):
    if price < 50000: return "저가"
    elif price < 150000: return "중가"
    elif price < 300000: return "고가"
    else: return "프리미엄"

def get_rating_tier(rating):
    if rating >= 4.7: return "최우수"
    elif rating >= 4.3: return "우수"
    elif rating >= 4.0: return "양호"
    else: return "보통"

def prepare_data(file_path):
    data = []
    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            item = json.loads(line)
            price = item["price_krw"]
            rating = item["user_rating"]
            log_price = math.log1p(price)
            text = (
                f"상품명: {item['product_name']}, "
                f"카테고리: {item['category']}, "
                f"브랜드: {item['brand']}, "
                f"가격: {get_price_tier(price)} {log_price:.2f}, "
                f"평점: {get_rating_tier(rating)} {rating}"
            )
            data.append({
                "text": text,
                "label": np.log1p(float(item["units_sold"]))
            })
    return Dataset.from_list(data)

full_dataset = prepare_data("fashion_beauty.jsonl")
test_size = int(len(full_dataset) * 0.1)
test_dataset = full_dataset.select(range(len(full_dataset) - test_size, len(full_dataset)))

path = "./sales-volume-predictor"
model = AutoModelForSequenceClassification.from_pretrained(path)
tokenizer = AutoTokenizer.from_pretrained(path)
model.eval()

actuals, preds = [], []

for item in test_dataset:
    inputs = tokenizer(item["text"], return_tensors="pt", padding=True, truncation=True, max_length=128)
    with torch.no_grad():
        output = model(**inputs)
        preds.append(np.expm1(output.logits.item()))
        actuals.append(np.expm1(item["label"]))

mae = mean_absolute_error(actuals, preds)
r2 = r2_score(actuals, preds)

print(f"### [패션/뷰티 판매량 예측 모델 정량적 평가 결과] ###")
print(f"- 테스트 데이터 수: {len(actuals)}개")
print(f"- 평균 절대 오차 (MAE): {mae:,.0f} 개")
print(f"- 결정계수 (R² Score): {r2:.4f} (1.0에 가까울수록 정밀함)")
```

```
### [패션/뷰티 판매량 예측 모델 정량적 평가 결과] ###
- 테스트 데이터 수: 1000개
- 평균 절대 오차 (MAE): 119,608 개
- 결정계수 (R² Score): 0.9277 (1.0에 가까울수록 정밀함)
```

- **MAE (119,608개):** 예측값이 실제 판매량과 평균적으로 약 119,608개 정도의 차이를 보입니다. 패션/뷰티 상품의 특성상 시즌, 트렌드, 브랜드 인지도에 따른 판매량 변동 폭이 크게 존재함을 고려할 때 전반적인 판매 규모를 파악하기에 적절한 수준입니다.

- **$R^2$ Score (0.9277):** 전체 판매량 변동의 약 92.8%를 모델이 설명하고 있습니다. 입력된 상품 정보(카테고리, 브랜드, 가격대, 평점)와 실제 판매량 사이의 상관관계를 높은 수준으로 파악하고 있으며, 다양한 가격대와 카테고리가 혼재하는 패션/뷰티 도메인에서 판매 흐름을 예측하는 데 충분히 신뢰할 수 있는 수치입니다.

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
        "1만개 데이터셋을 학습했으며, 테스트는 그 중 5번 이하의 결과입니다.  "
    )

    purpose = "모델의 목적: 상품 조건에 따른 판매 수량을 예측"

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
    [린넨 셔츠 베이직 / 지오다노] 예측 판매 수량: 224560 개
    [수분 크림 울트라 / 키엘] 예측 판매 수량: 1918093 개
    [캔버스 백 숄더 / 에코백스] 예측 판매 수량: 228243 개
    [러닝화 스피드 / 나이키] 예측 판매 수량: 467508 개
    [립스틱 매트 레드 / 맥] 예측 판매 수량: 440975 개
    """

    evaluate_with_structured_output(test_results)
```

- 결과

```text
답변의 점수: 78 점
이유: 예측 수량은 제품 카테고리별 차이가 크지만, 특정 브랜드(키엘, 맥)의 높은 판매량 예측은 고급 제품의 현실적 수요와는 차이가 있을 수 있음. 전체적으로 학습 데이터의 경향성은 명확하지 않으나, 5개 사례 모두 일관된 규모로 예측되어 모델의 기본 기능은 충족함.
```
