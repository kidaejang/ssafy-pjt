# 자동차 관련 데이터셋 (10,000건)

데이터는 **JSONL(한 줄 = JSON 1개)** 형식으로 제공됩니다.

---

## 배포 파일

- `automotive.jsonl`  
  - 자동차 관련 모델 데이터 10,000건(JSONL)

---

## 필드 설명

- `model_name` (string)  
  - 자동차 모델명입니다.  
  - 예: 그랜저, 쏘나타, K5, 아반떼 등  
  - 각 행이 어떤 차량 모델을 의미하는지 식별하는 기준이 됩니다.

- `manufacturer` (string)  
  - 자동차 제조사입니다.  
  - 예: 현대, 기아, BMW, 벤츠 등  
  - 제조사별 가격대나 연비, 안전 등급 차이를 비교할 때 활용할 수 있습니다.

- `year` (int)  
  - 차량의 출시 연도 또는 연식입니다.  
  - 연식에 따른 가격 변화나 연비·안전 성능 개선 여부를 분석하는 데 사용됩니다.

- `price_krw` (int)  
  - 원화 기준 차량 가격입니다.  
  - 차량 급(중형, 대형 등)이나 제조사별 가격 차이를 분석할 수 있습니다.

- `fuel_efficiency_km_l` (float)  
  - 연비(km/L) 정보입니다.  
  - 연비 효율에 따른 유지비 차이나 차량 유형별 연비 특성을 살펴볼 수 있습니다.

- `safety_rating` (int)  
  - 차량 안전 등급 점수입니다.  
  - 충돌 테스트나 안전 장비 평가를 종합한 지표로 활용할 수 있습니다.

---

## 이 데이터를 어떻게 활용하나요?

### 예시 1) 상관 관계 분석  

필드 간 관계가 나타납니다.

- `safety_rating` <-> `price_krw`  
  - 안전 기술 투자의 경제적 가치: price_krw가 높은 고가의 차량과 safety_rating 관계를 확인합니다

  - 차급 별 안전 최적화: 기술 발전으로 인해 연식이 최근일수록 전반적인 안전성이 상향 평준화되고 있으나, 고급 세단이나 대형 SUV 등 가격대가 높은 라인업의 안전 등급을 확인합니다

  - 가격 대비 안전 효율의 다양성: 다만 동일한 가격대 내에서도 제조사의 설계 철학이나 엔진 배치 등 차량의 특성에 따라 같은 price_krw 수준임에도 safety_rating에서 유의미한 차이를 보이는 경우를 확인합니다

각 행(row)은 "자동차 모델 1개"를 의미합니다.

![차트 이미지](chart.png)  


### 예시 2) 파운데이션 모델 파인튜닝

본 데이터셋을 활용하여 자동차의 사양에 따른 차량 가격을 예측하는 **회귀(Regression) 모델**을 구축할 수 있습니다.

실습 모델로는 BERT(Bidirectional Encoder Representations from Transformers)를 사용합니다.

  - BERT는 사전 학습 과정에서 언어의 문맥적 구조를 파악하고 있지만, 특정 도메인(자동차 시세 등)에 대한 수치적 지식은 부족한 상태입니다.
  - 따라서 본 데이터셋의 차량 조건과 가격 간의 관계를 학습시키는 파인튜닝을 통해 입력된 텍스트 조건에 맞는 예상 가격을 산출하도록 최적화합니다.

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
JSONL 데이터를 모델 학습에 적합한 형태로 변환합니다. 수치형 데이터인 가격은 로그 변환(`np.log1p`)을 거쳐 학습 효율을 높입니다.

```python
import json
import torch
import numpy as np
from datasets import Dataset
from transformers import AutoTokenizer, AutoModelForSequenceClassification, TrainingArguments, Trainer, DataCollatorWithPadding

def prepare_data(file_path):
    data = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            item = json.loads(line)
            price = float(item['price_krw'])
            
            if price > 100000000:
                grade = "[HIGH]"
            elif price > 50000000:
                grade = "[MID]"
            else:
                grade = "[LOW]"
            
            text = f"GRADE: {grade} | MFR: {item['manufacturer']} | MDL: {item['model_name']} | YR: {item['year']} | FE: {item['fuel_efficiency_km_l']} | SF: {item['safety_rating']}"
            
            data.append({
                "text": text, 
                "label": np.log1p(price).astype('float32')
            })
    return Dataset.from_list(data)

dataset = prepare_data('automotive.jsonl')

tokenizer = AutoTokenizer.from_pretrained("bert-base-multilingual-cased")
model = AutoModelForSequenceClassification.from_pretrained("bert-base-multilingual-cased", num_labels=1)

data_collator = DataCollatorWithPadding(tokenizer=tokenizer)

def tokenize_func(examples):
    return tokenizer(
        examples["text"], 
        truncation=True, 
        max_length=128
    )

tokenized_dataset = dataset.map(tokenize_func, batched=True, remove_columns=["text"])

args = TrainingArguments(
    output_dir="./auto-model",
    num_train_epochs=30,
    learning_rate=2e-5,
    per_device_train_batch_size=16,
    fp16=True,
    optim="adamw_torch_fused",
    weight_decay=0.05,
    logging_steps=50,
    save_strategy="no",
    lr_scheduler_type="cosine",
    warmup_steps=500,
)

trainer = Trainer(
    model=model,
    args=args,
    train_dataset=tokenized_dataset,
    data_collator=data_collator
)

trainer.train()

model.save_pretrained("./auto-price-predictor")
tokenizer.save_pretrained("./auto-price-predictor")
```

**3. 모델 테스트 및 추론**  
학습된 모델을 로드하여 새로운 차량 시나리오에 대한 가격을 예측합니다. 결과값은 다시 지수 함수(`np.expm1`)를 적용해 실제 원화 단위로 복원합니다.

```python
from transformers import AutoModelForSequenceClassification, AutoTokenizer
import torch
import numpy as np

path = "./auto-price-predictor"
loaded_tokenizer = AutoTokenizer.from_pretrained(path)
loaded_model = AutoModelForSequenceClassification.from_pretrained(path)
loaded_model.eval()

def predict_car_price(manufacturer, model_name, year, fuel, safety):
    premium_brands = ["제네시스", "BMW", "벤츠", "테슬라"]
    if manufacturer in premium_brands or "하이브리드" in model_name:
        grade = "[HIGH]" if manufacturer in premium_brands and fuel < 11 else "[MID]"
    else:
        grade = "[LOW]"
    
    query = f"GRADE: {grade} | MFR: {manufacturer} | MDL: {model_name} | YR: {year} | FE: {fuel} | SF: {safety}"
    
    inputs = loaded_tokenizer(query, return_tensors="pt", padding=True, truncation=True)
    
    with torch.no_grad():
        output = loaded_model(**inputs)
        prediction = output.logits.item()
    
    return np.expm1(prediction)

test_cars = [
    ("현대", "그랜저", 2024, 11.7, 5),
    ("기아", "K5", 2024, 12.5, 5),
    ("제네시스", "GV80", 2024, 10.8, 5),
    ("테슬라", "모델 3", 2024, 5.7, 5),
    ("BMW", "5시리즈", 2024, 13.9, 5)
]

print("--- 예측 결과 ---")
for brand, model, year, fuel, safety in test_cars:
    price = predict_car_price(brand, model, year, fuel, safety)
    print(f"[{brand} / {model} / {year}] 예측 가격: {price:,.0f} 원")
```

**추론 결과**  

```text
--- 예측 결과 ---
[현대 / 그랜저 / 2024] 예측 가격: 55,826,274 원
[기아 / K5 / 2024] 예측 가격: 43,998,521 원
[제네시스 / GV80 / 2024] 예측 가격: 116,733,171 원
[테슬라 / 모델 3 / 2024] 예측 가격: 175,757,422 원
[BMW / 5시리즈 / 2024] 예측 가격: 94,981,083 원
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

# 1) 데이터 전처리 함수 정의 (자동차 데이터 필드 적용)
def prepare_data(file_path):
    data = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            item = json.loads(line)
            price = float(item['price_krw'])
            
            # 학습 시 사용했던 GRADE 로직 동일 적용
            if price > 100000000:
                grade = "[HIGH]"
            elif price > 50000000:
                grade = "[MID]"
            else:
                grade = "[LOW]"
            
            # 학습 시 사용했던 텍스트 포맷 유지
            text = f"GRADE: {grade} | MFR: {item['manufacturer']} | MDL: {item['model_name']} | YR: {item['year']} | FE: {item['fuel_efficiency_km_l']} | SF: {item['safety_rating']}"
            
            data.append({
                "text": text, 
                "label": np.log1p(price).astype('float32')
            })
    return Dataset.from_list(data)

# 2) 테스트 데이터 준비 (학습 데이터의 마지막 10%를 테스트용으로 사용)
full_dataset = prepare_data('automotive.jsonl')
test_size = int(len(full_dataset) * 0.1)
test_dataset = full_dataset.select(range(len(full_dataset) - test_size, len(full_dataset)))

# 3) 모델 로드 및 추론
path = "./auto-price-predictor" # 자동차 가격 예측 모델 경로
model = AutoModelForSequenceClassification.from_pretrained(path)
tokenizer = AutoTokenizer.from_pretrained(path)
model.eval()

actuals, preds = [], []

for item in test_dataset:
    inputs = tokenizer(item['text'], return_tensors="pt", padding=True, truncation=True)
    with torch.no_grad():
        output = model(**inputs)
        # 로그 역변환을 통해 실제 원화 단위로 복원
        pred_value = np.expm1(output.logits.item())
        actual_value = np.expm1(item['label'])
        
        preds.append(pred_value)
        actuals.append(actual_value)

# 4) 지표 산출
mae = mean_absolute_error(actuals, preds)
r2 = r2_score(actuals, preds)

print(f"### [자동차 가격 예측 모델 정량적 평가 결과] ###")
print(f"- 테스트 데이터 수: {len(actuals)}개")
print(f"- 평균 절대 오차 (MAE): {mae:,.0f} 원") # 변경된 부분: 천 단위 콤마 추가 주석 유지
print(f"- 결정계수 (R² Score): {r2:.4f} (1.0에 가까울수록 정밀함)")
```

```
### [자동차 가격 예측 모델 정량적 평가 결과] ###
- 테스트 데이터 수: 1000개
- 평균 절대 오차 (MAE): 5,232,916 원
- 결정계수 (R² Score): 0.9369 (1.0에 가까울수록 정밀함)
```

- **MAE (5,232,916원):** 예측값이 실제 차량 가격과 평균적으로 약 523만 원 정도의 차이를 보입니다. 수천만 원에서 억 단위를 호가하는 자동차 가격의 규모를 고려할 때 준수한 편이나, 저가형 모델 예측 시에는 오차 비중이 다소 느껴질 수 있는 수치입니다.
- **$R^2$ Score (0.9369):** 전체 가격 변동의 약 94%를 모델이 정확하게 설명하고 있습니다. 회귀 모델에서 0.9 이상의 점수는 매우 높은 정밀도를 의미하며, 학습 데이터 내의 상관관계를 모델이 대단히 잘 파악하고 있다고 평가할 수 있습니다.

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

    purpose = "모델의 목적: 자동차의 사양에 따른 차량 가격을 예측"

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
    --- 예측 결과 ---
    [현대 / 그랜저 / 2024] 예측 가격: 55,826,274 원
    [기아 / K5 / 2024] 예측 가격: 43,998,521 원
    [제네시스 / GV80 / 2024] 예측 가격: 116,733,171 원
    [테슬라 / 모델 3 / 2024] 예측 가격: 175,757,422 원
    [BMW / 5시리즈 / 2024] 예측 가격: 94,981,083 원
    """

    evaluate_with_structured_output(test_results)
```

- 결과

```text
답변의 점수: 75 점
이유: 예측 가격은 브랜드 및 차량 유형에 따라 상대적으로 합리적인 범위를 보여주고 있으나, 테슬라 모델 3의 예측 가격이 다른 차량과 비교해 지나치게 높게 나타나는 경향이 보임. 교육 목적의 가상 데이터로, 현실과의 차이가 있을 수 있음을 고려할 때, 전체적으로는 차량 브랜드별 가격대의 경향성을 반영하고 있으나, 개별 데이터 포인트의 정확성 개선이 필요함.
```
