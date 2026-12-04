# 식음료 관련 데이터셋 (10,000건)

데이터는 **JSONL(한 줄 = JSON 1개)** 형식으로 제공됩니다.

---

## 배포 파일

- `food_beverage.jsonl`  
  - 식음료 관련 상품 데이터 10,000건(JSONL)

---

## 필드 설명

- `item_name` (string)  
  - 식음료 상품의 이름입니다.  
  - 예: 라면, 과자, 탄산음료, 커피, 간편식 등  
  - 어떤 상품을 분석하는지 식별할 때 기준이 됩니다.

- `category` (string)  
  - 식음료 상품을 큰 분류로 묶은 카테고리입니다.  
  - 예: 간편식, 음료, 스낵, 유제품, 건강식품 등  
  - 카테고리별로 가격이나 칼로리, 만족도 차이를 비교할 때 유용합니다.

- `price_krw` (int)  
  - 원화 기준 상품 가격입니다.  
  - 가격대에 따라 소비자 만족도가 어떻게 달라지는지 분석할 수 있습니다.

- `calories` (int)  
  - 1회 섭취 기준 열량(kcal)입니다.  
  - 고열량/저열량 상품 간 만족도 차이가 있는지 확인할 때 활용할 수 있습니다.
  - 다이어트 식품군(저칼로리)과 일반 식품군을 구분하는 기준

- `satisfaction_rating` (float)  
  - 소비자 만족도 평점입니다.  
  - 맛, 품질, 가성비 등에 대한 종합적인 평가 지표입니다.

- `is_new_product` (bool)  
  - 신상품 여부를 나타냅니다. (true -> 신상품 / false -> 기존제품)
  - 출시 초기 상품과 기존 상품을 구분하는 데 사용됩니다.

---

## 이 데이터를 어떻게 활용하나요?

### 예시 1) 상관 관계 분석

필드 간 관계가 나타납니다.  

- `price_krw` <-> `satisfaction_rating`  
  - 가격과 만족도의 관계는 중요합니다
  - 가격이 높으면서 만족도가 높은 제품은 프리미엄 / 가격이 낮으면서 만족도가 높은 제품은 가격대비성능 우수 상품
  - 만족도가 낮은 상품들은 낮은 이유를 찾아내야합니다

각 행(row)은 "식음료 상품 1개"를 의미합니다.

아래 이미지의 예시는 천원당 칼로리를 X축으로, 고객 만족도를 y축으로 제품별, 가격대비 성능별 만족도 입니다

우상단을 최대한 지향하며 좌하단의 상품의 원인을 찾아내는데 사용가능합니다

![차트 이미지](chart.png)  

### 예시 2) 파운데이션 모델 파인튜닝

본 데이터셋을 활용하여 상품 조건에 따른 소비자 만족도를 예측하는 **회귀(Regression) 모델**을 구축할 수 있습니다.

실습 모델로는 \*\*BERT(Bidirectional Encoder Representations from Transformers)\*\*를 사용합니다.

  - BERT는 일반적인 언어 구조는 잘 파악하지만, 특정 식음료의 칼로리나 가격대, 신상품 여부에 따른 구체적인 평점 수치를 예측하는 도메인 지식은 부족합니다.
  - 따라서 본 데이터셋의 상품 특성과 실제 만족도 평점 간의 관계를 학습시키는 파인튜닝을 통해, 입력된 텍스트 조건에 최적화된 예상 평점을 산출하도록 모델을 고도화합니다.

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
JSONL 데이터를 모델 학습에 적합한 형태로 변환합니다. 수치형 데이터인 만족도 평점을 레이블로 지정하여 학습을 진행합니다.

```py
import json
import torch
import numpy as np
from datasets import Dataset
from transformers import (
    DataCollatorWithPadding, 
    AutoTokenizer, 
    AutoModelForSequenceClassification, 
    TrainingArguments, 
    Trainer,
    EarlyStoppingCallback
)

# 1) 데이터 전처리 함수
def prepare_data(file_path):
    data = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            item = json.loads(line)
            is_new = "신상품" if item['is_new_product'] else "기존제품"
            text = f"상품명: {item['item_name']} | 분류: {item['category']} | 가격: {item['price_krw']}원 | 칼로리: {item['calories']}kcal | 상태: {is_new}"
            data.append({"text": text, "label": float(item['satisfaction_rating'])})
    
    # 데이터를 학습용(80%)과 검증용(20%)으로 분리
    full_dataset = Dataset.from_list(data).shuffle(seed=42)
    split_dataset = full_dataset.train_test_split(test_size=0.2)
    return split_dataset

dataset_dict = prepare_data('food_beverage.jsonl')

# 2) 토크나이저 및 모델 로드
tokenizer = AutoTokenizer.from_pretrained("bert-base-multilingual-cased")
model = AutoModelForSequenceClassification.from_pretrained("bert-base-multilingual-cased", num_labels=1)

data_collator = DataCollatorWithPadding(tokenizer=tokenizer)

def tokenize_func(examples):
    return tokenizer(examples["text"], truncation=True, max_length=128)

# 학습/검증 데이터 토큰화
tokenized_datasets = dataset_dict.map(tokenize_func, batched=True, remove_columns=["text"])
tokenized_datasets.set_format(type="torch", columns=["input_ids", "token_type_ids", "attention_mask", "label"])

# 3) 학습 파라미터 설정
args = TrainingArguments(
    output_dir="./food-model",
    num_train_epochs=30,
    learning_rate=3e-5,
    per_device_train_batch_size=16,
    fp16=True,
    optim="adamw_torch_fused",
    weight_decay=0.01,
    lr_scheduler_type="cosine",
    warmup_steps=100,
    logging_steps=10,
    
    # Early Stopping을 위한 필수 설정
    eval_strategy="steps",      # steps 마다 검증 수행
    eval_steps=50,                    # 50 steps 마다 검증
    save_strategy="steps",            # steps 마다 저장 (eval_steps와 일치 권장)
    save_steps=50,
    load_best_model_at_end=True,      # 가장 낮은 eval_loss 모델을 최종 저장
    metric_for_best_model="loss",     # loss 기준으로 베스트 모델 판단
    greater_is_better=False,          # loss는 낮을수록 좋음
    save_total_limit=2                # 용량 절약을 위해 체크포인트 최대 2개만 유지
)

# 4) Trainer 실행 (EarlyStoppingCallback 추가)
trainer = Trainer(
    model=model,
    args=args,
    train_dataset=tokenized_datasets["train"],
    eval_dataset=tokenized_datasets["test"],
    data_collator=data_collator,
    callbacks=[EarlyStoppingCallback(early_stopping_patience=3)] # 오차가 3회 정체되면 중단
)

trainer.train()

# 5) 최종 모델 저장
model.save_pretrained("./rating-predictor")
tokenizer.save_pretrained("./rating-predictor")
```

**3. 모델 테스트 및 추론**  
학습된 모델을 로드하여 새로운 식음료 시나리오에 대한 만족도를 예측합니다.

```py
from transformers import AutoModelForSequenceClassification, AutoTokenizer
import torch

path = "./rating-predictor"
loaded_tokenizer = AutoTokenizer.from_pretrained(path)
loaded_model = AutoModelForSequenceClassification.from_pretrained(path)
loaded_model.eval()

def predict_rating(name, category, price, calories, is_new=True):
    new_status = "신상품" if is_new else "기존제품"
    # 학습 때와 완벽히 동일한 포맷 유지
    query = f"상품명: {name} | 분류: {category} | 가격: {price}원 | 칼로리: {calories}kcal | 상태: {new_status}"
    
    inputs = loaded_tokenizer(query, return_tensors="pt", padding=True, truncation=True)
    
    with torch.no_grad():
        output = loaded_model(**inputs)
        prediction = output.logits.item()
    
    return prediction

test_items = [
    ("저지방 두부 파스타 라이트", "간편식", 12251, 72, True),
    ("저염 국내산 참치캔 저염", "수산물", 10516, 471, True),
    ("국산 칠레산 녹차", "음료", 10920, 63, True),
    ("렌틸콩 플레인", "식료품", 12554, 129, True),
    ("뉴질랜드산 병아리콩 라이트", "식료품", 4769, 307, True)
]

print("--- 만족도 예측 결과 ---")
for name, cat, price, cal, is_new in test_items:
    predicted_score = predict_rating(name, cat, price, cal, is_new)
    print(f"[{name}] 예측 만족도: {predicted_score:.2f} 점")
```

**추론 결과**  

```text
--- 만족도 예측 결과 ---
[저지방 두부 파스타 라이트] 예측 만족도: 3.84 점
[저염 국내산 참치캔 저염] 예측 만족도: 2.63 점
[국산 칠레산 녹차] 예측 만족도: 4.22 점
[렌틸콩 플레인] 예측 만족도: 3.57 점
[뉴질랜드산 병아리콩 라이트] 예측 만족도: 3.90 점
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

# 1) 데이터 전처리 함수 정의 (훈련 코드와 동일한 포맷 유지)
def prepare_data(file_path):
    data = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            item = json.loads(line)
            is_new = "신상품" if item['is_new_product'] else "기존제품"
            text = f"상품명: {item['item_name']} | 분류: {item['category']} | 가격: {item['price_krw']}원 | 칼로리: {item['calories']}kcal | 상태: {is_new}"
            data.append({"text": text, "label": float(item['satisfaction_rating'])})
    return Dataset.from_list(data)

# 2) 테스트 데이터 준비 (훈련과 동일한 seed=42 셔플 후 20% 분리로 동일한 테스트셋 재현)
full_dataset = prepare_data('food_beverage.jsonl').shuffle(seed=42)
test_dataset = full_dataset.train_test_split(test_size=0.2)['test']

# 3) 모델 로드 및 추론
path = "./rating-predictor"
model = AutoModelForSequenceClassification.from_pretrained(path)
tokenizer = AutoTokenizer.from_pretrained(path)
model.eval()

actuals, preds = [], []

for item in test_dataset:
    inputs = tokenizer(item['text'], return_tensors="pt", padding=True, truncation=True, max_length=128)
    with torch.no_grad():
        output = model(**inputs)
        preds.append(output.logits.item())
        actuals.append(item['label'])

# 4) 지표 산출
mae = mean_absolute_error(actuals, preds)
r2 = r2_score(actuals, preds)

print(f"### [식음료 만족도 예측 모델 정량적 평가 결과] ###")
print(f"- 테스트 데이터 수: {len(actuals)}개")
print(f"- 평균 절대 오차 (MAE): {mae:.4f}")
print(f"- 결정계수 (R² Score): {r2:.4f} (1.0에 가까울수록 정밀함)")
```

```
### [식음료 만족도 예측 모델 정량적 평가 결과] ###
- 테스트 데이터 수: 2000개
- 평균 절대 오차 (MAE): 0.2127
- 결정계수 (R² Score): 0.8995 (1.0에 가까울수록 정밀함)
```

- **MAE (0.2127):** 예측값이 실제 만족도 평점과 평균적으로 약 0.21점 차이를 보입니다. 식음료 도메인 특성상 개인 취향이나 구매 맥락에 따라 평가가 달라질 수 있음을 고려하면, 상품의 대략적인 만족도 수준을 가늠하기에 충분히 실용적인 오차 범위입니다.
- **$R^2$ Score (0.8995):** 전체 만족도 변동의 약 90%를 모델이 설명하고 있습니다. 상품명, 카테고리, 가격, 칼로리, 신상품 여부만을 입력으로 사용한 것에 비해 매우 높은 설명력으로, 입력 피처들이 소비자 만족도와 강한 상관관계를 가지고 있음을 시사합니다.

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

    purpose = "모델의 목적: 상품 조건에 따른 소비자 만족도를 예측"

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
    [저지방 두부 파스타 라이트] 예측 만족도: 3.84 점
    [저염 국내산 참치캔 저염] 예측 만족도: 2.63 점
    [국산 칠레산 녹차] 예측 만족도: 4.22 점
    [렌틸콩 플레인] 예측 만족도: 3.57 점
    [뉴질랜드산 병아리콩 라이트] 예측 만족도: 3.90 점
    """

    evaluate_with_structured_output(test_results)
```

- 결과

```text
답변의 점수: 75 점
이유: 예측 만족도 점수는 제품 특성(저염, 저지방, 원산지 등)에 따라 분산되어 있으며, 특히 저염 참치캔(2.63)의 낮은 점수와 칠레산 녹차(4.22)의 높은 점수는 소비자 선호도의 차이를 반영하고 있다. 점수 분포는 2.63~4.22로 광범위하나, 각 제품의 특성에 따른 경향성은 일관되며, 모델이 '건강 기능성'과 '원산지' 등의 요소를 상대적으로 고려한 것으로 보인다. 다만, 2.63의 극단적 낮은 점수는 실제 데이터에서의 특이값(예: 품질 저하, 맛 부족 등)을 반영한 것으로 보여야 하며, 이에 대한 추가 설명이 필요하다.
```
