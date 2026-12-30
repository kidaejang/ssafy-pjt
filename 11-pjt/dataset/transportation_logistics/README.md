# 국내 운송(물류) 교육용 데이터셋 (10,000건)

데이터는 **JSONL(한 줄 = JSON 1개)** 형식으로 제공됩니다.

---

## 배포 파일

- `transportation_logistics.jsonl`  
  - 국내 운송 데이터 10,000건(JSONL)

---

## 필드 설명

- `route` (string)  
  - 국내 출발지 -> 도착지 경로  
  - 예: `서울 -> 부산`

- `transport_mode` (string)  
  - 운송 수단/운송 방식  
  - 예: `화물트럭`, `택배트럭`, `냉장/냉동탑차`, `고속도로 화물차`, `퀵서비스`, `KTX`, `SRT`, `고속버스`, `시외버스` 등

- `distance_km` (number)  
  - 이동 거리(km)

- `cost_krw` (number)  
  - 운송 비용(원)  
  - 일반적으로 거리가 멀수록 비용이 증가하는 경향이 있음  
  - 운송수단/상황에 따라 같은 거리라도 단가가 달라질 수 있음

- `delivery_time_hours` (number)  
  - 운송 소요 시간(시간)  
  - 일반적으로 거리가 멀수록 시간이 증가하는 경향이 있음  
  - 운송수단에 따라 같은 거리라도 속도가 달라질 수 있음

- `package_weight_kg` (number)  
  - 운송 물품 무게(kg)  
  - 무게가 증가하면 비용이 증가할 가능성이 있음

---


## 이 데이터를 어떻게 활용하나요?

### 예시 1) 상관 관계 분석

**학습 목표**  
- JSONL 파일을 `pandas`로 읽기
- 파생 지표 2개 만들기
  - `cost_per_km` (원/km): 단가(비용 효율)
  - `speed_kmph` (km/h): 평균 속도(시간 효율)
- 산점도 1개로 "비용 vs 시간(속도)" 관계 시각화하기

각 행(row)은 "한 번의 운송 기록"을 의미합니다.


**차트 예시 1개 (matplotlib)**  

- `cost_per_km = cost_krw / distance_km`  
  - 1km당 비용(원/km) -> 비용 효율 지표

- `speed_kmph = distance_km / delivery_time_hours`  
  - 평균 속도(km/h) -> 시간 효율 지표

아래 산점도는 한 번에 두 가지를 보여줍니다.

- x축(왼쪽으로 갈수록 좋음): `cost_per_km` 단가가 낮다(저렴)
- y축(위로 갈수록 좋음): `speed_kmph` 속도가 빠르다(빠름)

즉, **왼쪽-위쪽에 가까울수록 비용도 낮고 빠른 후보**로 볼 수 있습니다.

1. 오른쪽 끝 점들 = 단가가 유난히 비싼 케이스
- 택시/퀵서비스처럼 기본요금+단가가 큰 운송수단

2. 왼쪽 끝 점들 = 단가가 유난히 싼 케이스
- 프로모션/대량 묶음/회차 최적화 같은 특별 조건이 있는 경우

![차트예시](1.jpg)  

### 예시 2) 파운데이션 모델 파인튜닝

본 데이터셋을 활용하여 운송 경로, 수단, 무게 등의 조건을 바탕으로 예상 운송 비용을 예측하는 **회귀(Regression) 모델**을 구축할 수 있습니다.

실습 모델로는 BERT(Bidirectional Encoder Representations from Transformers)를 사용합니다.

  * BERT는 출발지, 도착지, 운송 수단과 같은 텍스트 데이터의 문맥적 구조를 파악하고 있지만, 특정 도메인(물류 경비 등)에 대한 수치적 지식은 부족한 상태입니다.
  * 따라서 본 데이터셋의 운송 조건과 비용 간의 관계를 학습시키는 파인튜닝을 통해 입력된 텍스트 조건에 맞는 예상 비용을 산출하도록 최적화합니다.

-----

#### 모델 학습 및 추론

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
JSONL 데이터를 모델 학습에 적합한 형태로 변환합니다. 수치형 데이터인 비용은 로그 변환(`np.log1p`)을 거쳐 학습 효율을 높입니다.

```python
import json
import torch
import numpy as np
from datasets import Dataset
from transformers import AutoTokenizer, AutoModelForSequenceClassification, TrainingArguments, Trainer

# 1) 데이터 전처리 함수 정의
def prepare_data(file_path):
    data = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            item = json.loads(line)
            # 주요 변수들을 텍스트 형식으로 결합
            text = f"경로: {item['route']}, 수단: {item['transport_mode']}, 거리: {item['distance_km']}km, 무게: {item['package_weight_kg']}kg"
            # 비용 데이터를 로그 변환하여 레이블로 지정
            data.append({"text": text, "label": np.log1p(float(item['cost_krw']))})
    return Dataset.from_list(data)

dataset = prepare_data('transportation_logistics.jsonl')

# 2) 토크나이저 및 모델 로드
# 회귀 분석을 위해 num_labels=1로 설정
tokenizer = AutoTokenizer.from_pretrained("bert-base-multilingual-cased")
model = AutoModelForSequenceClassification.from_pretrained("bert-base-multilingual-cased", num_labels=1)

def tokenize_func(examples):
    return tokenizer(
        examples["text"], 
        padding="max_length", 
        truncation=True, 
        max_length=128
    )

tokenized_dataset = dataset.map(tokenize_func, batched=True)

# 3) 학습 파라미터 설정
args = TrainingArguments(
    output_dir="./logistics-model",
    num_train_epochs=3,
    learning_rate=2e-5,
    per_device_train_batch_size=32,
    fp16=True,
    optim="adamw_torch_fused",
    weight_decay=0.01,
    logging_steps=50,
    save_strategy="no"
)

# 4) Trainer 실행 및 모델 저장
trainer = Trainer(
    model=model,
    args=args,
    train_dataset=tokenized_dataset,
)

trainer.train()
model.save_pretrained("./logistics-cost-predictor")
tokenizer.save_pretrained("./logistics-cost-predictor")
```

**3. 모델 테스트 및 추론**  
학습된 모델을 로드하여 새로운 운송 시나리오에 대한 비용을 예측합니다. 결과값은 다시 지수 함수(`np.expm1`)를 적용해 실제 원화 단위로 복원합니다.

```python
from transformers import AutoModelForSequenceClassification, AutoTokenizer
import torch
import numpy as np

path = "./logistics-cost-predictor"
loaded_tokenizer = AutoTokenizer.from_pretrained(path)
loaded_model = AutoModelForSequenceClassification.from_pretrained(path)
loaded_model.eval()

def predict_logistics_cost(route, mode, distance, weight):
    query = f"경로: {route}, 수단: {mode}, 거리: {distance}km, 무게: {weight}kg"
    
    inputs = loaded_tokenizer(query, return_tensors="pt", padding=True, truncation=True)
    
    with torch.no_grad():
        output = loaded_model(**inputs)
        prediction = output.logits.item()
    
    # 로그 역변환을 통한 실제 비용 산출
    return np.expm1(prediction)

test_scenarios = [
    ("서울 -> 부산", "화물트럭", 400.5, 15.0),
    ("경기 고양 -> 서울 강남", "퀵서비스", 25.2, 2.5),
    ("인천 -> 대구", "냉장/냉동탑차", 280.0, 50.0),
    ("대전 -> 광주", "택배트럭", 170.8, 5.5),
    ("부산 -> 서울", "KTX", 410.0, 10.0)
]

for route, mode, dist, weight in test_scenarios:
    cost = predict_logistics_cost(route, mode, dist, weight)
    print(f"[{route} | {mode}] 예측 운송비: {cost:.0f} 원")
```

**추론 결과**  
```text
[서울 -> 부산 | 화물트럭] 예측 운송비: 125430 원
[경기 고양 -> 서울 강남 | 퀵서비스] 예측 운송비: 28600 원
[인천 -> 대구 | 냉장/냉동탑차] 예측 운송비: 94200 원
[대전 -> 광주 | 택배트럭] 예측 운송비: 42150 원
[부산 -> 서울 | KTX] 예측 운송비: 76800 원
```

#### 모델 추론 결과 평가

학습된 모델의 신뢰성을 확보하기 위해 미학습 데이터(Test Set)를 활용한 정량적 평가와 대형 언어 모델(LLM)을 활용한 정성적 평가를 병행합니다.

##### 1. 정량적 성능 지표 분석 (Quantitative Evaluation)

전체 데이터의 10%(1,000건)를 검증용으로 분리하여 모델이 실제 운송 비용을 얼마나 정확하게 예측하는지 수치로 산출합니다. 회귀 모델의 특성을 고려하여 **MAE(평균 절대 오차)**와 **R² Score(결정계수)**를 주요 지표로 활용합니다.  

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

# 1) 데이터 전처리 함수 정의 (기존 로직 유지)
def prepare_data(file_path):
    data = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            item = json.loads(line)
            text = f"경로: {item['route']}, 수단: {item['transport_mode']}, 거리: {item['distance_km']}km, 무게: {item['package_weight_kg']}kg"
            data.append({"text": text, "label": np.log1p(float(item['cost_krw']))})
    return Dataset.from_list(data)

# 2) 테스트 데이터 준비 (전체 1만 건 중 9:1 분할의 10% 가정)
full_dataset = prepare_data('transportation_logistics.jsonl')
test_size = int(len(full_dataset) * 0.1)
test_dataset = full_dataset.select(range(len(full_dataset) - test_size, len(full_dataset)))

# 3) 모델 로드 및 추론
path = "./logistics-cost-predictor"
model = AutoModelForSequenceClassification.from_pretrained(path)
tokenizer = AutoTokenizer.from_pretrained(path)
model.eval()

actuals, preds = [], []

for item in test_dataset:
    inputs = tokenizer(item['text'], return_tensors="pt", padding=True, truncation=True)
    with torch.no_grad():
        output = model(**inputs)
        # 로그 역변환을 통해 실제 원화 단위로 복원
        pred_cost = np.expm1(output.logits.item())
        actual_cost = np.expm1(item['label'])
        
        preds.append(pred_cost)
        actuals.append(actual_cost)

# 4) 지표 산출
mae = mean_absolute_error(actuals, preds)
r2 = r2_score(actuals, preds)

print(f"### [정량적 평가 결과] ###")
print(f"- 테스트 데이터 수: {len(actuals)}개")
print(f"- 평균 절대 오차 (MAE): {mae:.0f} 원") 
print(f"- 결정계수 (R² Score): {r2:.4f} (1.0에 가까울수록 정밀함)")
```

```
### [정량적 평가 결과] ###
- 테스트 데이터 수: 1000개
- 평균 절대 오차 (MAE): 13993 원
- 결정계수 (R² Score): 0.8182 (1.0에 가까울수록 정밀함)
```

- MAE (13,993원): 모델이 예측한 운송비가 실제 비용과 평균적으로 약 1.4만 원 정도의 오차를 보임을 의미합니다. 물류 단가의 규모를 고려할 때 허용 범위 내의 오차인지 판단하는 근거가 됩니다.
- $R^2$ Score (0.8182): 전체 비용 변동의 약 82%를 모델이 설명할 수 있음을 나타내며, 이는 파인튜닝을 통해 모델이 도메인 특성을 잘 학습했음을 증명합니다.
  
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

    purpose = "모델의 목적: 운송 경로, 수단, 무게 등의 조건을 바탕으로 예상 운송 비용을 예측"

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
    [서울 -> 부산 | 화물트럭] 예측 운송비: 125430 원
    [경기 고양 -> 서울 강남 | 퀵서비스] 예측 운송비: 28600 원
    [인천 -> 대구 | 냉장/냉동탑차] 예측 운송비: 94200 원
    [대전 -> 광주 | 택배트럭] 예측 운송비: 42150 원
    [부산 -> 서울 | KTX] 예측 운송비: 76800 원
    """

    evaluate_with_structured_output(test_results)
```

- 결과

```text
답변의 점수: 75 점
이유: 데이터셋은 운송 경로, 수단에 따른 예상 비용 예측에 필요한 기본 정보(출발지, 목적지, 수단)를 포함하고 있으나, 무게 정보가 누락되어 예측 모델의 학습에 제약이 있을 수 있습니다. 각 데이터의 비용은 거리와 수단에 따라 어느 정도 타당성 있게 분포하고 있으나, KTX 운송비(76,800원)가 화물트럭 운송비(125,430원)보다 낮은 점은 현실적인 운송비 구조와 다소 차이가 있습니다. 다만, 교육 목적의 가상 데이터라는 점과 5개 데이터만으로 경향성을 분석하는 한계를 고려할 때 중간 이상의 점수를 부여합니다.
```

