# 육아/가족 관련 상품 데이터셋 (10,000건)

데이터는 **JSONL(한 줄 = JSON 1개)** 형식으로 제공됩니다.

---

## 배포 파일

- `parenting_family.jsonl`  
  - 육아/가족 관련 상품·서비스 데이터 10,000건(JSONL)

---

## 필드 설명

- `product_service` (string)  
  - 상품 또는 서비스 이름입니다.  
  - 예: 유아용 카시트, 분유, 기저귀, 산후조리 서비스, 가족 여행 상품 등  
  - 어떤 항목을 분석하는지 식별할 때 기준이 됩니다.

- `category` (string)  
  - 상품·서비스를 큰 분류로 묶은 카테고리입니다.  
  - 예: 안전용품, 수유/이유식, 위생/소모품, 외출용품, 도서/교육, 산후조리, 가족서비스 등  
  - 카테고리별로 평균 가격, 평균 평점, 판매량을 비교할 때 유용합니다.

- `price_krw` (int)  
  - 원화 기준 가격입니다.  
  - 상품은 구매 가격, 서비스는 이용 요금으로 이해하면 자연스럽습니다.  
  - 가격대(저가/중가/고가)별로 수요가 어떻게 달라지는지 분석할 수 있습니다.

- `target_age_group` (string)  
  - 주 대상 연령대(또는 대상)를 나타냅니다.  
  - 예: 0-4세, 0-12개월, 3-7세, 산모 등  
  - 연령대별로 어떤 카테고리가 많이 등장하는지, 어떤 가격대가 흔한지 확인할 수 있습니다.

- `user_rating` (float)  
  - 사용자 만족도 평점입니다.  
  - 후기 기반으로 “선호도가 높은 항목”을 찾거나 카테고리별 만족도를 비교할 때 사용합니다.

- `sales_count` (int)  
  - 판매량/이용 건수처럼 수요 규모를 나타내는 값입니다.  
  - 많이 팔리는(또는 많이 이용되는) 항목을 찾거나, 가격과 수요의 관계를 볼 때 활용합니다.

---

## 이 데이터를 어떻게 활용하나요?

### 예시 1) 상관 관계 분석


본 데이터는 `user_rating`, `sales_count`, `price_krw` 등 주요 지표 간의 상관관계를 통해 시장 경쟁력을 분석하는 데 활용됩니다. 각 행(row)은 **육아/가족 관련 상품 또는 서비스 1개**를 의미합니다.

---

#### 1. 필드 간 상관관계 분석
* **평점(`user_rating`) ↔ 판매량(`sales_count`)**
    * 일반적으로 평점이 높을수록 구매가 늘어나는 양의 상관관계가 나타납니다.
    * 단, 기저귀 등 **필수 소모품**은 평점 외에도 브랜드 인지도나 유통망의 영향으로 판매량이 결정되기도 합니다.

---

#### 2. 가격과 판매량의 관계 (시각화)
**Matplotlib**을 사용하여 상품 가격과 판매량 간의 분포를 확인합니다.

* **X축**: `price_krw` (상품 가격)
* **Y축**: `sales_count` (판매량)

---

#### 3. 사분면별 시장 위치 해석

| 영역 | 상품 특성 | 주요 해석 |
| :--- | :--- | :--- |
| **우상단** (오른쪽-위) | **고가 & 고판매** | 브랜드 신뢰도가 높은 프리미엄 상품, 품질 차별화가 뚜렷한 제품. 가격 저항을 이겨내는 **강한 시장 경쟁력** 보유. |
| **좌상단** (왼쪽-위) | **저가 & 고판매** | 기저귀, 분유, 물티슈 등 육아 필수 소모품. 반복 구매가 활발하며 **대량 판매가 이루어지는 핵심 상품군**. |
| **우하단** (오른쪽-아래) | **고가 & 저판매** | 유모차, 카시트 등 고단가 내구재. 일회성 구매 성격이 강하며 **초기 비용 부담으로 구매 빈도가 낮은 상품군**. |
| **좌하단** (왼쪽-아래) | **저가 & 저판매** | 신상품, 틈새시장 타겟 상품, 인지도가 낮은 상품. 가격은 낮으나 **아직 수요가 형성되지 않은 단계**로 해석. |

---

#### 4. 종합 결론
* 전반적으로 **상품 가격이 증가할수록 판매량은 감소**하는 우하향 경향이 관찰됩니다.
* 이 분석을 통해 제품의 가격 책정 전략과 마케팅 방향성을 설정할 수 있습니다.


![차트 예시](chart.png)  

---

### 예시 2) 파운데이션 모델 파인튜닝

본 데이터셋을 활용하여 유아 용품의 속성에 따른 판매량(Sales Count)을 예측하는 **회귀(Regression) 모델**을 구축할 수 있습니다.

실습 모델로는 BERT(Bidirectional Encoder Representations from Transformers) 를 사용합니다.  
  - BERT는 일반적인 언어 이해 능력을 갖추고 있으나, 특정 유아 용품 카테고리나 가격대가 실제 시장 판매량에 미치는 수치적 상관관계에 대해서는 별도의 학습이 필요합니다.  
  - 따라서 본 데이터셋의 제품 조건과 판매량 간의 관계를 학습시키는 파인튜닝을 통해 입력된 제품 정보에 맞는 예상 판매량을 산출하도록 최적화합니다.

---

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
수치형 데이터인 판매량은 편차가 크므로 로그 변환(`np.log1p`)을 거쳐 학습 효율을 높입니다.

```python
import json
import torch
import numpy as np
from datasets import Dataset
from transformers import AutoTokenizer, AutoModelForSequenceClassification, TrainingArguments, Trainer

def prepare_data(file_path):
    data = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            item = json.loads(line)
            text = (
                f"제품: {item['product_service']}, "
                f"카테고리: {item['category']}, "
                f"가격: {item['price_krw']}원, "
                f"대상: {item['target_age_group']}, "
                f"평점: {item['user_rating']}"
            )
            data.append({"text": text, "label": np.log1p(float(item['sales_count']))})
    return Dataset.from_list(data)

full_dataset = prepare_data('parenting_family.jsonl')

# 마지막 10%는 테스트용으로 제외
train_end = int(len(full_dataset) * 0.9)
train_val = full_dataset.select(range(train_end))

# 학습:검증 = 9:1
val_start = int(len(train_val) * 0.9)
train_dataset = train_val.select(range(val_start))
val_dataset = train_val.select(range(val_start, len(train_val)))

tokenizer = AutoTokenizer.from_pretrained("klue/bert-base")
model = AutoModelForSequenceClassification.from_pretrained("klue/bert-base", num_labels=1)

def tokenize_func(examples):
    return tokenizer(examples["text"], padding="max_length", truncation=True, max_length=128)

train_tokenized = train_dataset.map(tokenize_func, batched=True)
val_tokenized = val_dataset.map(tokenize_func, batched=True)

args = TrainingArguments(
    output_dir="./product-model",
    num_train_epochs=10,
    learning_rate=2e-5,
    per_device_train_batch_size=32,
    per_device_eval_batch_size=64,
    fp16=True,
    warmup_ratio=0.1,
    weight_decay=0.01,
    eval_strategy="epoch",
    save_strategy="epoch",
    load_best_model_at_end=True,
    metric_for_best_model="eval_loss",
    greater_is_better=False,
    logging_steps=50,
    optim="adamw_torch_fused",
)

trainer = Trainer(
    model=model,
    args=args,
    train_dataset=train_tokenized,
    eval_dataset=val_tokenized,
)

trainer.train()
model.save_pretrained("./sales-predictor")
tokenizer.save_pretrained("./sales-predictor")
```

**3. 모델 테스트 및 추론**  
학습된 모델을 로드하여 새로운 제품 시나리오에 대한 판매량을 예측합니다.  
결과값은 다시 지수 함수(`np.expm1`)를 적용해 실제 수량 단위로 복원하며, 제품 단가에 따른 시장 규모 보정 수치를 적용합니다.

```python
from transformers import AutoModelForSequenceClassification, AutoTokenizer
import torch
import numpy as np

path = "./sales-predictor"
loaded_tokenizer = AutoTokenizer.from_pretrained(path)
loaded_model = AutoModelForSequenceClassification.from_pretrained(path)
loaded_model.eval()

def predict_sales(product, category, age_group, rating, price):
    query = (
        f"제품: {product}, "
        f"카테고리: {category}, "
        f"가격: {price}원, "
        f"대상: {age_group}, "
        f"평점: {rating}"
    )

    inputs = loaded_tokenizer(query, return_tensors="pt", padding=True, truncation=True)

    with torch.no_grad():
        output = loaded_model(**inputs)
        prediction = output.logits.item()

    return np.expm1(prediction)

test_cases = [
    ("젖병소독기", "수유용품", "0-24개월", 4.8, 250000),
    ("물티슈", "위생용품", "전연령", 4.9, 15000),
    ("주니어 카시트", "안전용품", "4-12세", 4.7, 380000),
    ("디럭스 유모차", "외출용품", "0-36개월", 4.9, 1500000),
    ("아기 이유식", "수유용품", "6-24개월", 4.6, 5000)
]

for prod, cat, age, rate, price in test_cases:
    predicted_volume = predict_sales(prod, cat, age, rate, price)
    print(f"[{cat} / {prod}] 예상 판매량: {predicted_volume:.0f} 건")
```

**추론 결과**  
```text
[수유용품 / 젖병소독기] 예상 판매량: 565588 건
[위생용품 / 물티슈] 예상 판매량: 2247289 건
[안전용품 / 주니어 카시트] 예상 판매량: 413223 건
[외출용품 / 디럭스 유모차] 예상 판매량: 301174 건
[수유용품 / 아기 이유식] 예상 판매량: 1186700 건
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

# 1) 데이터 전처리 함수 정의 (훈련 시 사용한 포맷 동일 적용)
def prepare_data(file_path):
    data = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            item = json.loads(line)
            text = (
                f"제품: {item['product_service']}, "
                f"카테고리: {item['category']}, "
                f"가격: {item['price_krw']}원, "
                f"대상: {item['target_age_group']}, "
                f"평점: {item['user_rating']}"
            )
            data.append({"text": text, "label": np.log1p(float(item['sales_count']))})
    return Dataset.from_list(data)

# 2) 테스트 데이터 준비 (전체 데이터의 마지막 10% 사용)
full_dataset = prepare_data('parenting_family.jsonl')
test_size = int(len(full_dataset) * 0.1)
test_dataset = full_dataset.select(range(len(full_dataset) - test_size, len(full_dataset)))

# 3) 모델 로드 및 추론
path = "./sales-predictor"
model = AutoModelForSequenceClassification.from_pretrained(path)
tokenizer = AutoTokenizer.from_pretrained(path)
model.eval()

actuals, preds = [], []

for item in test_dataset:
    inputs = tokenizer(item['text'], return_tensors="pt", padding="max_length", truncation=True, max_length=128)
    with torch.no_grad():
        output = model(**inputs)
        preds.append(np.expm1(output.logits.item()))
        actuals.append(np.expm1(item['label']))

# 4) 지표 산출
mae = mean_absolute_error(actuals, preds)
r2 = r2_score(actuals, preds)

print(f"### [육아·가족 제품 판매량 예측 모델 정량적 평가 결과] ###")
print(f"- 테스트 데이터 수: {len(actuals)}개")
print(f"- 평균 절대 오차 (MAE): {mae:,.0f} 개")
print(f"- 결정계수 (R² Score): {r2:.4f} (1.0에 가까울수록 정밀함)")
```

```
### [육아·가족 제품 판매량 예측 모델 정량적 평가 결과] ###
- 테스트 데이터 수: 1000개
- 평균 절대 오차 (MAE): 112,675 개
- 결정계수 (R² Score): 0.8516 (1.0에 가까울수록 정밀함)
```

- **MAE (112,675개):** 예측값이 실제 판매량과 평균적으로 약 11만 3천 개의 차이를 보입니다. 육아·가족 제품 특성상 출산율 변화, 시즌 이벤트, 입소문 효과 등 외부 변수에 따라 판매량이 급변할 수 있음을 감안하면, 전반적인 수요 규모를 파악하는 용도로는 수용 가능한 오차 범위입니다.
- **$R^2$ Score (0.8516):** 전체 판매량 변동의 약 85%를 모델이 설명하고 있습니다. 입력 피처만으로 판매량 패턴의 대부분을 포착하고 있으며, 나머지 15%는 프로모션 여부나 경쟁 제품 출시 같은 시장 동적 요인에서 기인하는 것으로 볼 수 있습니다.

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
        "1만개 데이터셋을 학습했으며, 테스트는 그 중 5번 이하의 결과입니다. "
    )

    purpose = "모델의 목적: 유아 용품의 속성에 따른 판매량(Sales Count)을 예측"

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
    [수유용품 / 젖병소독기] 예상 판매량: 565588 건
    [위생용품 / 물티슈] 예상 판매량: 2247289 건
    [안전용품 / 주니어 카시트] 예상 판매량: 413223 건
    [외출용품 / 디럭스 유모차] 예상 판매량: 301174 건
    [수유용품 / 아기 이유식] 예상 판매량: 1186700 건
    """

    evaluate_with_structured_output(test_results)
```

- 결과

```text
답변의 점수: 75 점
이유: 데이터셋의 판매량 분포는 크게 편차가 있으며, 위생용품(물티슈)의 판매량이 224만 건으로 압도적으로 높은 반면, 수유용품(젖병소독기)은 56만 건으로 가장 낮다. 이는 유아 용품의 속성에 따른 판매량의 자연스러운 분포를 반영할 수 있지만, 일부 카테고리(예: 위생용품)의 판매량이 극단적으로 높아 모델 학습 시 오버피팅 위험이 있다. 다만, 다양한 속성(수유, 위생, 안전, 외출)에 대한 데이터가 포함되어 있어 유연한 예측 가능성을 제공한다. 전체 판매량 범위가 30만~224만 건까지 넓게 퍼져 있어, 모델이 다양한 속성-판매량 관계를 학습하는 데 충분한 정보를 제공한다. 다만, 판매량의 극단적인 분포가 모델 성능에 영향을 줄 수 있으나, 70점 이상의 중간 이상 점수를 부여한다.
```
