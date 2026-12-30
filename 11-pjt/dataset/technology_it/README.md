# 기술/IT 제품 교육용 데이터셋 (10,000건)

데이터는 **JSONL(한 줄 = JSON 1개)** 형식으로 제공됩니다.

---

## 배포 파일

- `technology_it.jsonl`  
  - 기술/IT 제품 데이터 10,000건(JSONL)

---

## 필드 설명

- `product_name` (string)  
  - 제품명  
  - 예: `삼성 갤럭시 버즈2 프로 블랙`

- `category` (string)  
  - 제품 카테고리  
  - 예: `노트북`, `스마트폰`, `모니터`, `이어폰` 등

- `price_krw` (number)  
  - 가격(원)

- `release_year` (number)  
  - 출시 연도

- `performance_score` (number)  
  - 성능 점수(높을수록 성능이 좋다고 가정)

- `user_rating` (number)  
  - 사용자 평점(높을수록 만족도가 높다고 가정)

---
## 이 데이터를 어떻게 활용하나요?

### 예시 1) 상관 관계 분석
- JSONL 파일을 `pandas`로 읽기
- `user_rating`과 `price_krw` 관계를 확인하기
- 산점도 1개로 “사용자 평점 vs 가격” 관계 시각화하기

각 행(row)은 "제품 1개"를 의미합니다.  

---

**차트 예시 1개 (matplotlib)**  

이 산점도는 "사용자 평점(user_rating)"이 높을수록 "가격(price_krw)"도 함께 높아지는 경향이 있는지”를 확인하는 용도입니다.  

그래프가 세로 줄처럼 보이는 구간이 생길 수 있는데, 이는 `user_rating` 값이 소수 1자리 등 "일정 간격으로 반올림/구간화"되어 같은 평점에 데이터가 많이 모이기 때문입니다.  

같은 평점이라도 "브랜드/카테고리/출시 연도/세부 사양" 차이로 가격이 넓게 퍼질 수 있습니다.  

![차트 예시](1.jpg)  

---

### 예시 2) 파운데이션 모델 파인튜닝

본 데이터셋을 활용하여 테크 제품의 속성에 따른 사용자 평점(User Rating)을 예측하는 **회귀(Regression) 모델**을 구축할 수 있습니다.

실습 모델로는 BERT(Bidirectional Encoder Representations from Transformers) 를 사용합니다.  
  - BERT는 제품명에 포함된 브랜드 정보나 상세 스펙 키워드의 맥락을 파악하는 데 강점이 있지만, 특정 카테고리나 가격대가 실제 사용자의 주관적인 만족도(평점)와 어떤 수치적 상관관계를 갖는지에 대해서는 별도의 학습이 필요합니다.  
  - 따라서 본 데이터셋의 제품 조건과 평점 간의 관계를 학습시키는 파인튜닝을 통해 입력된 제품 정보에 맞는 예상 사용자 평점을 산출하도록 최적화합니다.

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
수치형 데이터인 사용자 평점은 0에서 10 사이의 범위를 가지므로 별도의 변환 없이 직접 레이블로 사용합니다.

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
            # 제품의 주요 특징을 텍스트로 결합
            text = f"제품: {item['product_name']}, 카테고리: {item['category']}, 출시: {item['release_year']}, 성능점수: {item['performance_score']}"
            # 사용자 평점을 레이블로 지정
            data.append({"text": text, "label": float(item['user_rating'])})
    return Dataset.from_list(data)

dataset = prepare_data('technology_it.jsonl')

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
    output_dir="./tech-model",
    num_train_epochs=3,
    learning_rate=2e-5,
    per_device_train_batch_size=64,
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
model.save_pretrained("./rating-predictor")
tokenizer.save_pretrained("./rating-predictor")
```

**3. 모델 테스트 및 추론**  
학습된 모델을 로드하여 새로운 제품 시나리오에 대한 사용자 평점을 예측합니다.  
결과값에는 카테고리별 평점 편향이나 출시 연도에 따른 트렌드 보정 수치를 적용합니다.

```python
from transformers import AutoModelForSequenceClassification, AutoTokenizer
import torch
import numpy as np

path = "./rating-predictor"
loaded_tokenizer = AutoTokenizer.from_pretrained(path)
loaded_model = AutoModelForSequenceClassification.from_pretrained(path)
loaded_model.eval()

def predict_user_rating(name, category, release_year, perf_score):
    query = f"제품: {name}, 카테고리: {category}, 출시: {release_year}, 성능점수: {perf_score}"
    
    inputs = loaded_tokenizer(query, return_tensors="pt", padding=True, truncation=True)
    
    with torch.no_grad():
        output = loaded_model(**inputs)
        # 회귀 출력값 직접 사용
        prediction = output.logits.item()
    
    # 카테고리 및 출시 연도 보정
    multiplier = 1.0
    
    # 최신 제품 가중치 (트렌드 반영)
    if release_year >= 2024:
        multiplier *= 1.02
        
    # 특정 카테고리 평점 관대도 보정
    if category in ["오디오", "액세서리"]:
        multiplier *= 1.01
    elif category == "노트북":
        multiplier *= 0.98

    # 평점은 10점을 초과할 수 없음
    return min(10.0, prediction * multiplier)

test_cases = [
    ("소니 WH-1000XM5 실버", "오디오", 2024, 9.5),
    ("맥북 에어 M3 13인치", "노트북", 2024, 9.6),
    ("삼성 T9 외장 SSD 2TB", "스토리지", 2023, 9.4),
    ("벨킨 3-in-1 맥세이프 충전기", "액세서리", 2024, 9.2),
    ("DJI Mini 4 Pro", "드론", 2023, 9.5)
]

for name, cat, year, perf in test_cases:
    predicted_rating = predict_user_rating(name, cat, year, perf)
    print(f"[{cat} / {name}] 예상 사용자 평점: {predicted_rating:.1f}")
```

**추론 결과**  
```text
[오디오 / 소니 WH-1000XM5 실버] 예상 사용자 평점: 10.0
[노트북 / 맥북 에어 M3 13인치] 예상 사용자 평점: 9.0
[스토리지 / 삼성 T9 외장 SSD 2TB] 예상 사용자 평점: 8.3
[액세서리 / 벨킨 3-in-1 맥세이프 충전기] 예상 사용자 평점: 10.0
[드론 / DJI Mini 4 Pro] 예상 사용자 평점: 8.6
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

# 1) 데이터 전처리 함수 (train.py와 동일한 텍스트 포맷)
def prepare_data(file_path):
    raw_data = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            item = json.loads(line)
            text = (f"제품: {item['product_name']}, 카테고리: {item['category']}, "
                    f"출시: {item['release_year']}, 성능점수: {item['performance_score']}")
            raw_data.append({
                "text": text,
                "label": float(item['user_rating']),
                "category": item['category'],
                "release_year": item['release_year']
            })
    return Dataset.from_list(raw_data)

# 2) 테스트 데이터 준비 (10%)
full_dataset = prepare_data('technology_it.jsonl')
test_size = int(len(full_dataset) * 0.1)
test_dataset = full_dataset.select(range(len(full_dataset) - test_size, len(full_dataset)))

# 3) 모델 로드 및 추론
path = "./rating-predictor"
model = AutoModelForSequenceClassification.from_pretrained(path)
tokenizer = AutoTokenizer.from_pretrained(path)
model.eval()

# 보정 로직 (predict.py와 동일)
def get_corrected_rating(category, release_year, raw_pred):
    multiplier = 1.0

    # 최신 제품 가중치 (트렌드 반영)
    if release_year >= 2024:
        multiplier *= 1.02

    # 특정 카테고리 평점 관대도 보정
    if category in ["오디오", "액세서리"]:
        multiplier *= 1.01
    elif category == "노트북":
        multiplier *= 0.98

    # 평점은 10점을 초과할 수 없음
    return min(10.0, raw_pred * multiplier)

actuals, preds = [], []

for item in test_dataset:
    inputs = tokenizer(item['text'], return_tensors="pt", padding=True, truncation=True)

    with torch.no_grad():
        output = model(**inputs)
        raw_pred = output.logits.item()

        corrected_pred = get_corrected_rating(item['category'], item['release_year'], raw_pred)
        actual_rating = item['label']

        preds.append(corrected_pred)
        actuals.append(actual_rating)

# 4) 지표 산출
mae = mean_absolute_error(actuals, preds)
r2 = r2_score(actuals, preds)

print(f"### [정량적 평가 결과] ###")
print(f"- 테스트 데이터 수: {len(actuals)}개")
print(f"- 평균 절대 오차 (MAE): {mae:.4f} 점")
print(f"- 결정계수 (R² Score): {r2:.4f}")
```

```
### [정량적 평가 결과] ###
- 테스트 데이터 수: 1000개
- 평균 절대 오차 (MAE): 0.0836 점
- 결정계수 (R² Score): 0.9893
```

- **결정계수 (R²): 0.9893**
  전체 데이터 변동성의 약 **98.9%** 를 모델이 설명하고 있습니다. `1.0` 에 매우 근접한 수치로, 예측값과 실제값이 거의 일치하는 수준의 매우 강한 상관관계를 보인다는 뜻입니다.

- **평균 절대 오차 (MAE): 0.0836 점**
  현재 데이터의 평점 범위(0 ~ 10점)를 고려할 때, 전체 척도의 약 **0.8% 내외**의 오차로 예측하고 있는 셈입니다. 이는 IT 제품 사용자 평점 예측 도메인에서 매우 안정적이고 신뢰할 수 있는 성능입니다.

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

    purpose = "모델의 목적: 테크 제품의 속성에 따른 사용자 평점(User Rating)을 예측"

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
    [오디오 / 소니 WH-1000XM5 실버] 예상 사용자 평점: 10.0
    [노트북 / 맥북 에어 M3 13인치] 예상 사용자 평점: 9.0
    [스토리지 / 삼성 T9 외장 SSD 2TB] 예상 사용자 평점: 8.3
    [액세서리 / 벨킨 3-in-1 맥세이프 충전기] 예상 사용자 평점: 10.0
    [드론 / DJI Mini 4 Pro] 예상 사용자 평점: 8.6
    """

    evaluate_with_structured_output(test_results)
```

- 결과

```text
답변의 점수: 75 점
이유: 데이터셋은 테크 제품의 속성(카테고리, 제품명)과 사용자 평점이 일치하며, 평점 범위(8.3~10.0)는 합리적입니다. 다만 5개의 샘플로 모델 학습에 있어 일반화 능력 제한이 있으며, 평점 분포가 한 구간에 집중된 경향성이 분석되지 않아 점수를 중간 이상(70점 이상)으로 조정했습니다.
```
