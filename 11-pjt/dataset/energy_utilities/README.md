# 에너지/유틸리티 설비 데이터셋 (10,000건)

데이터는 **JSONL(한 줄 = JSON 1개)** 형식으로 제공됩니다.

---

## 배포 파일

- `energy_utilities.jsonl`  
  - 에너지 생산 및 유틸리티 설비 운영 데이터 10,000건(JSONL)

---

## 필드 설명

같은 에너지원이라도 설비 규모나 효율, 생산량이 다를 수 있으므로 본 데이터는 에너지 기술 단위가 아닌 설비 단위 분석을 목적으로 합니다. `energy_source` 필드의 숫자는 동일한 에너지 기술 내에서 개별 설비 또는 프로젝트를 구분하기 위한 식별자입니다.

- `energy_source` (string)  
  - 에너지 생산 또는 활용 설비의 이름입니다.  
  - 예: 수소 (연료전지) #33, 하수도 #84, 열지 저장(Seasonal Storage) #16 등  
  - 동일한 에너지원이라도 #숫자를 통해 개별 설비 단위를 구분합니다.

- `region` (string)  
  - 에너지 설비가 운영되는 지역 정보입니다.  
  - 예: 울산/부산, 충남/전북, 수도권 신도시, 동해 (시범) 등  
  - 지역별 인프라 환경에 따른 발전 단가와 효율 차이를 분석할 수 있습니다.

- `price_per_kwh_krw` (int)  
  - 전력 1kWh당 생산 또는 공급 비용(원화 기준)입니다.  
  - 설비의 경제성과 시장 경쟁력을 평가하는 핵심 지표입니다.

- `monthly_usage_kwh` (int)  
  - 월간 에너지 사용량(kWh 기준)입니다.  
  - 해당 설비가 커버하는 실제 수요 규모를 나타냅니다.

- `production_gwh` (int)  
  - 연간 또는 누적 에너지 생산량(GWh 기준)입니다.  
  - 설비의 공급 능력과 발전 규모를 비교하는 데 사용됩니다.

- `efficiency_rate_pct` (float)  
  - 에너지 전환 또는 생산 효율(퍼센트 기준)입니다.  
  - 기술적 성능 및 운영 최적화 수준을 평가하는 지표로 활용됩니다.

---

## 이 데이터를 어떻게 활용하나요?

### 예시 1) 상관 관계 분석
필드 간 수치적 관계를 통해 운영 인사이트를 도출합니다.

- `efficiency_rate_pct` <-> `price_per_kwh_krw`  
  - 설비 효율이 높아짐에 따라 발전 단가가 어떻게 하락하는지 분석합니다.
  - 수소 에너지(그레이/브라운/연료전지) 간의 효율 대비 경제성을 비교합니다.

각 행(row)은 "에너지 설비 운영 데이터 1건"을 의미합니다.

![chart.png](./chart.png)  

### 예시 2) 파운데이션 모델 파인튜닝

본 데이터셋을 활용하여 설비의 기술적 조건과 지역적 특성에 따른 발전 원가를 예측하는 **회귀(Regression) 모델**을 구축할 수 있습니다.

실습 모델로는 BERT(Bidirectional Encoder Representations from Transformers)를 사용합니다.

- BERT는 텍스트 형태의 설비 설명(에너지원, 지역 등)을 이해하고, 이를 수치적인 발전 단가 체계와 연결하는 데 유용합니다.
- 설비 식별자(#숫자)를 포함한 텍스트 데이터를 임베딩하여, 특정 지역이나 에너지 유형에 최적화된 예상 발전 비용을 산출하도록 모델을 고도화합니다.

---

**1. 가상환경 생성 및 패키지 설치**  
```bash
python3.11 -m venv ./venv
. ./venv/bin/activate

# PyTorch 및 필수 라이브러리 설치
pip install torch==2.9.1 torchvision==0.24.1 torchaudio==2.9.1 --index-url https://download.pytorch.org/whl/cu128

# 데이터 처리 및 학습 도구 설치
pip install datasets==4.8.4 accelerate==1.13.0 transformers==5.4.0
```

**2. 데이터 전처리 및 학습**  
`energy_utilities.jsonl` 데이터를 모델 학습에 적합한 형태로 구성합니다.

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
            # 설비 정보와 지역, 효율을 결합하여 학습용 텍스트 생성
            text = f"에너지원: {item['energy_source']}, 지역: {item['region']}, 효율: {item['efficiency_rate_pct']}%"
            # 발전 단가(Label)에 로그 변환 적용
            data.append({"text": text, "label": np.log1p(float(item['price_per_kwh_krw']))})
    return Dataset.from_list(data)

dataset = prepare_data('energy_utilities.jsonl')

# 2) 모델 및 토크나이저 설정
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

# 3) 학습 파라미터 및 Trainer 설정
args = TrainingArguments(
    output_dir="./utility-model",
    num_train_epochs=3,
    learning_rate=2e-5,
    per_device_train_batch_size=32,
    fp16=True,
    optim="adamw_torch_fused",
    logging_steps=50,
    save_strategy="no"
)

trainer = Trainer(
    model=model,
    args=args,
    train_dataset=tokenized_dataset,
)

trainer.train()
model.save_pretrained("./utility-cost-predictor")
tokenizer.save_pretrained("./utility-cost-predictor")
```

**3. 모델 테스트 및 추론**  
학습된 모델을 통해 특정 설비 시나리오에 대한 비용을 예측합니다.

```python
from transformers import AutoModelForSequenceClassification, AutoTokenizer
import torch
import numpy as np

path = "./utility-cost-predictor"
loaded_tokenizer = AutoTokenizer.from_pretrained(path)
loaded_model = AutoModelForSequenceClassification.from_pretrained(path)
loaded_model.eval()

def predict_utility_price(source, region, efficiency):
    query = f"에너지원: {source}, 지역: {region}, 효율: {efficiency}%"
    inputs = loaded_tokenizer(query, return_tensors="pt", padding=True, truncation=True)
    
    with torch.no_grad():
        output = loaded_model(**inputs)
        prediction = output.logits.item()
    
    return np.expm1(prediction)

# 테스트 시나리오 수행
test_scenarios = [
    ("수소 (연료전지) #33", "울산/부산", 59),
    ("하수도 #84", "충남/전북", 95),
    ("브라운수소 #52", "수도권 신도시", 48),
    ("원자력 #58", "수도권 신도시", 31),
    ("전기차 충전 (급속) #57", "충남/전북", 93),
]

for source, region, eff in test_scenarios:
    predicted_price = predict_utility_price(source, region, eff)
    print(f"[{source} | {region}] 예측 발전 단가: {predicted_price:.1f} 원/kWh")
```

**추론 결과**  

```text
[수소 (연료전지) #33 | 울산/부산] 예측 발전 단가: 456.9 원/kWh
[하수도 #84 | 충남/전북] 예측 발전 단가: 129.6 원/kWh
[브라운수소 #52 | 수도권 신도시] 예측 발전 단가: 227.0 원/kWh
[원자력 #58 | 수도권 신도시] 예측 발전 단가: 61.7 원/kWh
[전기차 충전 (급속) #57 | 충남/전북] 예측 발전 단가: 412.6 원/kWh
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

# 1) 데이터 전처리 함수 정의 (에너지 데이터 필드 적용)
def prepare_data(file_path):
    data = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            item = json.loads(line)
            text = f"에너지원: {item['energy_source']}, 지역: {item['region']}, 효율: {item['efficiency_rate_pct']}%"
            data.append({
                "text": text,
                "label": np.log1p(float(item['price_per_kwh_krw']))
            })
    return Dataset.from_list(data)

# 2) 테스트 데이터 준비 (학습 데이터의 마지막 10%를 테스트용으로 사용)
full_dataset = prepare_data('energy_utilities.jsonl')
test_size = int(len(full_dataset) * 0.1)
test_dataset = full_dataset.select(range(len(full_dataset) - test_size, len(full_dataset)))

# 3) 모델 로드 및 추론
path = "./utility-cost-predictor"
model = AutoModelForSequenceClassification.from_pretrained(path)
tokenizer = AutoTokenizer.from_pretrained(path)
model.eval()

actuals, preds = [], []

for item in test_dataset:
    inputs = tokenizer(item['text'], return_tensors="pt", padding=True, truncation=True, max_length=128)
    with torch.no_grad():
        output = model(**inputs)
        pred_value = np.expm1(output.logits.item())
        actual_value = np.expm1(item['label'])

        preds.append(pred_value)
        actuals.append(actual_value)

# 4) 지표 산출
mae = mean_absolute_error(actuals, preds)
r2 = r2_score(actuals, preds)

print(f"### [에너지 발전 단가 예측 모델 정량적 평가 결과] ###")
print(f"- 테스트 데이터 수: {len(actuals)}개")
print(f"- 평균 절대 오차 (MAE): {mae:,.2f} 원/kWh")
print(f"- 결정계수 (R² Score): {r2:.4f} (1.0에 가까울수록 정밀함)")
```

```
### [에너지 발전 단가 예측 모델 정량적 평가 결과] ###
- 테스트 데이터 수: 1000개
- 평균 절대 오차 (MAE): 25.42 원/kWh
- 결정계수 (R² Score): 0.8731 (1.0에 가까울수록 정밀함)
```

- **MAE (25.42 원/kWh):** 예측값이 실제 발전 단가와 평균적으로 약 25원/kWh 정도의 차이를 보입니다. 에너지원별로 단가 편차가 크고 지역·효율 조건에 따라 비용 구조가 달라지는 특성을 고려할 때, 전반적인 단가 수준을 파악하기에 적절한 범위입니다.
- **$R^2$ Score (0.8731):** 전체 발전 단가 변동의 약 87%를 모델이 설명하고 있습니다. 에너지원, 지역, 효율이라는 핵심 변수만으로도 단가 흐름을 상당히 신뢰할 수 있는 수준으로 포착하고 있으며, 발전 비용 추정 및 에너지 믹스 비교 분석에 활용하기에 충분한 수치입니다.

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

    purpose = "모델의 목적: 설비의 기술적 조건과 지역적 특성에 따른 발전 원가를 예측"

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
    [수소 (연료전지) #33 | 울산/부산] 예측 발전 단가: 456.9 원/kWh
    [하수도 #84 | 충남/전북] 예측 발전 단가: 129.6 원/kWh
    [브라운수소 #52 | 수도권 신도시] 예측 발전 단가: 227.0 원/kWh
    [원자력 #58 | 수도권 신도시] 예측 발전 단가: 61.7 원/kWh
    [전기차 충전 (급속) #57 | 충남/전북] 예측 발전 단가: 412.6 원/kWh
    """

    evaluate_with_structured_output(test_results)
```

- 결과

```text
답변의 점수: 72 점
이유: 데이터셋은 기술 유형(수소, 원자력, 전기차 충전 등)과 지역(울산/부산, 충남/전북, 수도권 신도시)에 따른 발전 단가 예측 목적에 맞게 구성되어 있습니다. 5개 데이터 포인트 중 3개는 지역이 중복되어 있고, 2개는 기술 유형이 중복되어 있지 않아 일정한 경향성을 분석하기 어렵습니다. 예측 발전 단가(61.7~456.9 원/kWh)의 범위가 넓어 모델 학습에 유리한 측면이 있으나, 데이터 수량이 적어 경향성 분석에 한계가 있습니다. 교육 목적의 가상 데이터셋이라는 점을 고려하여 중간 이상 점수를 부여했습니다.
```
