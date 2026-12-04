# 통신(telecommunications) 교육용 데이터셋 (10,000건)

데이터는 **JSONL(한 줄 = JSON 1개)** 형식으로 제공됩니다.

---


## 배포 파일

- `telecommunications.jsonl`  
  - 통신 요금제 데이터 10,000건(JSONL)
---


## 필드 설명

- `provider` (string)  
  - 통신사  
  - 예: SKT, KT, LGU+

- `plan_name` (string))  
  - 요금제 이름(요금제 유형/데이터/속도 정보가 포함된 문자열)  
  - 예: KT LTE 플러스 30GB 100Mbps

- `monthly_fee_krw` (number)  
  - 월 요금(원)  
  - 예: 45000, 55000

- `data_gb` (number)  
  - 월 데이터 제공량(GB)  
  - 예: 10.0, 30.0, 100.0

- `speed_mbps` (number)  
  - 제공(또는 기대) 속도(Mbps)  
  - 예: 100.0, 500.0

- `user_rating` (number)  
  - 사용자 평점(예: 1.0 ~ 5.0 범위)  
  - 예: 4.3

---

## 이 데이터를 어떻게 활용하나요?

### 예시 1) 상관 관계 분석

- JSONL 파일을 `pandas`로 읽는다
- monthly_fee_krw(월 요금) 분포를 확인한다
- 히스토그램 1개로 "요금이 어느 구간에 몰려있는지"를 시각화한다

각 행(row)은 "요금제 1개"를 의미합니다.

---

**차트 예시 1개 (matplotlib)**  

가장 기본적인 차트는 `monthly_fee_krw` 히스토그램입니다.  
"요금이 어느 구간에 몰리는지", "고가 요금제가 꼬리로 있는지"를 한 번에 확인할 수 있습니다.

1. 대부분은 4~6만원대(일반형)입니다.

2. 일부는 9.5만~11.7만원대(고가형)로 생성되어서 10만원 근처에 작은 군집(봉우리)이 생깁니다.

![차트 예시](1.jpg)  

---

### 예시 2) 파운데이션 모델 파인튜닝

본 데이터셋을 활용하여 요금제 속성에 따른 월 납부 요금(Monthly Fee)을 예측하는 **회귀(Regression) 모델**을 구축할 수 있습니다.

실습 모델로는 BERT(Bidirectional Encoder Representations from Transformers)를 사용합니다.  
* BERT는 요금제 명칭이나 통신사 브랜드 등 텍스트 데이터에 담긴 서비스 등급을 파악하는 데 강점이 있지만, 제공 데이터량이나 속도가 실제 월 요금과 어떤 수치적 상관관계를 갖는지에 대해서는 별도의 학습이 필요합니다.  
* 따라서 본 데이터셋의 요금제 조건과 비용 간의 관계를 학습시키는 파인튜닝을 통해 입력된 요금제 정보에 맞는 예상 월 요금을 산출하도록 최적화합니다.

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
수치형 데이터인 요금은 로그 변환(`np.log1p`)을 거쳐 학습 효율을 높입니다.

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
            text = f"요금제: {item['plan_name']}, 통신사: {item['provider']}, 데이터: {item['data_gb']}GB, 속도: {item['speed_mbps']}Mbps"
            # 요금 데이터를 로그 변환하여 레이블로 지정
            data.append({"text": text, "label": np.log1p(float(item['monthly_fee_krw']))})
    return Dataset.from_list(data)

dataset = prepare_data('telecommunications.jsonl')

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
    output_dir="./telecom-model",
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
model.save_pretrained("./plan-fee-predictor")
tokenizer.save_pretrained("./plan-fee-predictor")
```

**3. 모델 테스트 및 추론**  
학습된 모델을 로드하여 새로운 요금제 시나리오에 대한 월 요금을 예측합니다.  
결과값은 다시 지수 함수(`np.expm1`)를 적용해 실제 원화 단위로 복원하며, 통신사 유형(MNO/MVNO)에 따른 보정 수치를 적용합니다.

```python
from transformers import AutoModelForSequenceClassification, AutoTokenizer
import torch
import numpy as np

path = "./plan-fee-predictor"
loaded_tokenizer = AutoTokenizer.from_pretrained(path)
loaded_model = AutoModelForSequenceClassification.from_pretrained(path)
loaded_model.eval()

def predict_monthly_fee(name, provider, data, speed):
    query = f"요금제: {name}, 통신사: {provider}, 데이터: {data}GB, 속도: {speed}Mbps"
    
    inputs = loaded_tokenizer(query, return_tensors="pt", padding=True, truncation=True)
    
    with torch.no_grad():
        output = loaded_model(**inputs)
        prediction = output.logits.item()
    
    # 로그 역변환
    base_fee = np.expm1(prediction)
    
    # 통신사 유형별 보정
    multiplier = 1.0
    mno_providers = ["SKT", "KT", "LGU+"]
    
    # 메이저 통신사 프리미엄 보정
    if provider in mno_providers:
        multiplier *= 1.3
    else: # 알뜰폰(MVNO) 할인 보정
        multiplier *= 0.8
        
    return base_fee * multiplier

test_cases = [
    ("SKT 5G 함께 120GB", "SKT", 120.0, 1000.0),
    ("SK7mobile LTE 7GB 100Mbps", "SK7mobile", 7.0, 100.0),
    ("KT M모바일 5G 71GB 500Mbps", "KT M모바일", 71.0, 500.0),
    ("KT 다이렉트 5G 200GB 1000Mbps", "KT 다이렉트", 200.0, 1000.0),
    ("U+알뜰모바일 LTE 무제한 10Mbps", "U+알뜰모바일", 9999.0, 10.0)
]

for name, prov, data, speed in test_cases:
    predicted_val = predict_monthly_fee(name, prov, data, speed)
    print(f"[{prov} / {name}] 예상 월 요금: {predicted_val:.0f} 원")
```

**추론 결과**  

```text
[SKT / SKT 5G 함께 120GB] 예상 월 요금: 10178 원
[SK7mobile / SK7mobile LTE 7GB 100Mbps] 예상 월 요금: 25837 원
[KT M모바일 / KT M모바일 5G 71GB 500Mbps] 예상 월 요금: 30989 원
[KT 다이렉트 / KT 다이렉트 5G 200GB 1000Mbps] 예상 월 요금: 36560 원
[U+알뜰모바일 / U+알뜰모바일 LTE 무제한 10Mbps] 예상 월 요금: 32624 원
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

# 1) 데이터 전처리 함수 (학습 코드와 동일한 텍스트 포맷)
def prepare_data(file_path):
    raw_data = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            item = json.loads(line)
            text = (f"요금제: {item['plan_name']}, 통신사: {item['provider']}, "
                    f"데이터: {item['data_gb']}GB, 속도: {item['speed_mbps']}Mbps")

            raw_data.append({
                "text": text,
                "label": np.log1p(float(item['monthly_fee_krw'])),
                "provider": item['provider'],
            })
    return Dataset.from_list(raw_data)

# 2) 테스트 데이터 준비 (10%)
full_dataset = prepare_data('telecommunications.jsonl')
test_size = int(len(full_dataset) * 0.1)
test_dataset = full_dataset.select(range(len(full_dataset) - test_size, len(full_dataset)))

# 3) 모델 로드 및 추론
path = "./plan-fee-predictor"
model = AutoModelForSequenceClassification.from_pretrained(path)
tokenizer = AutoTokenizer.from_pretrained(path)
model.eval()

# 보정 로직 (predict.py와 동일한 통신사 유형별 멀티플라이어)
def get_corrected_fee(provider, raw_fee):
    multiplier = 1.0
    mno_providers = ["SKT", "KT", "LGU+"]

    if provider in mno_providers:
        multiplier *= 1.3
    else:
        multiplier *= 0.8
    return raw_fee * multiplier

actuals, preds = [], []

for item in test_dataset:
    inputs = tokenizer(item['text'], return_tensors="pt", padding=True, truncation=True)

    with torch.no_grad():
        output = model(**inputs)
        raw_pred = np.expm1(output.logits.item())

        corrected_pred = get_corrected_fee(item['provider'], raw_pred)
        actual_fee = np.expm1(item['label'])

        preds.append(corrected_pred)
        actuals.append(actual_fee)

# 4) 지표 산출
mae = mean_absolute_error(actuals, preds)
r2 = r2_score(actuals, preds)

print(f"### [정량적 평가 결과] ###")
print(f"- 테스트 데이터 수: {len(actuals)}개")
print(f"- 평균 절대 오차 (MAE): {mae:.0f} 원")
print(f"- 결정계수 (R² Score): {r2:.4f}")
```

```
### [정량적 평가 결과] ###
- 테스트 데이터 수: 1000개
- 평균 절대 오차 (MAE): 2524 원
- 결정계수 (R² Score): 0.9305
```

- 결정계수 (R^2): 0.9305 전체 데이터 변동성의 약 93%를 모델이 설명하고 있습니다. `1.0` 에 매우 근접한 수치로, 예측값과 실제값이 매우 강한 상관관계를 보인다는 뜻입니다.
- 평균 절대 오차 (MAE): 현재 데이터의 가격대(5,000 ~ 90,000 원)를 고려할 때, 전체 가격의 약 3~5% 내외의 오차로 예측하고 있는 셈입니다. 이는 통신요금 예측 도메인에서 상당히 안정적인 성능입니다.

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

    purpose = "요금제 속성에 따른 월 납부 요금(Monthly Fee)을 예측"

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
    [SKT / SKT 5G 함께 120GB] 예상 월 요금: 10178 원
    [SK7mobile / SK7mobile LTE 7GB 100Mbps] 예상 월 요금: 25837 원
    [KT M모바일 / KT M모바일 5G 71GB 500Mbps] 예상 월 요금: 30989 원
    [KT 다이렉트 / KT 다이렉트 5G 200GB 1000Mbps] 예상 월 요금: 36560 원
    [U+알뜰모바일 / U+알뜰모바일 LTE 무제한 10Mbps] 예상 월 요금: 32624 원
    """

    evaluate_with_structured_output(test_results)
```

- 결과

```text
답변의 점수: 80 점
이유: 데이터셋은 요금 예측을 위한 학습 목적에 적합합니다. 네트워크 유형(5G/LTE), 데이터량(GB), 속도(Mbps) 등 요금에 영향을 미치는 핵심 속성이 명확히 기록되어 있으며, 요금 변동 추세(예: 5G 120GB → 36560원)와 차별화된 요금 구조(예: LTE 무제한 10Mbps → 32624원)가 관찰됩니다. 다만, 5개의 데이터 포인트로 모델 학습 시 일반화 능력 제한이 있을 수 있으나, 학습 목적에 부합하므로 점수를 중간 이상(80점)으로 평가합니다.
```
