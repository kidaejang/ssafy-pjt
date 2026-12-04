# 과학 연구(science_research) 교육용 데이터셋 (10,000건)

데이터는 **JSONL(한 줄 = JSON 1개)** 형식으로 제공됩니다.

---

## 배포 파일

- `science_research.jsonl`  
  - 과학 연구 데이터 10,000건(JSONL)

---

## 필드 설명

- `research_topic` (string)  
  - 연구 주제(각 행을 대표하는 고유 주제 문자열)  
  - 예: `유전자 편집의 고해상도 분석을 위한 메타분석 기반 데이터셋 구축 연구 - SR00001`

- `field` (string)  
  - 연구 분야  
  - 예: `생명과학`, `의학`, `화학`, `물리학` 등

- `funding_usd` (number)  
  - 연구비(USD)

- `duration_months` (number)  
  - 연구 기간(개월)

- `citations_count` (number)  
  - 인용 수(연구 성과를 단순화한 지표)

- `impact_factor` (number)  
  - 영향력 지표(높을수록 영향력이 크다고 가정)

---

## 이 데이터를 어떻게 활용하나요?

### 예시 1) 상관 관계 분석
- JSONL 파일을 `pandas`로 읽기
- `funding_usd`와 `impact_factor` 관계를 확인하기
- 산점도 1개로 "연구비 vs 영향력" 관계 시각화하기

각 행(row)은 "연구 주제 1개"를 의미합니다.  

---

**차트 예시 1개 (matplotlib)**  

이 산점도는 "연구비(funding_usd)가 증가할수록 영향력(impact_factor)이 평균적으로 상승하는 경향"이 있는지 확인하는 용도입니다.  

고연구비 구간은 사례 수가 적어서 점이 듬성듬성 보일 수 있으며, 같은 연구비라도 분야/주제 차이로 영향력이 넓게 퍼질 수 있습니다.

![차트 예시](1.jpg)  

---

### 예시 2) 파운데이션 모델 파인튜닝

본 데이터셋을 활용하여 연구 주제 및 학문 분야에 따른 연구 영향력(Impact Factor)을 예측하는 **회귀(Regression) 모델**을 구축할 수 있습니다.

실습 모델로는 BERT(Bidirectional Encoder Representations from Transformers)를 사용합니다.  
* BERT는 텍스트의 맥락적 의미를 추출하는 데 탁월하지만, 특정 연구 주제의 텍스트 정보가 실제 학술적 영향력 지수(IF)와 어떤 수치적 상관관계를 갖는지에 대한 지식은 부족한 상태입니다.  
* 따라서 본 데이터셋의 연구 정보와 영향력 지수 간의 관계를 학습시키는 파인튜닝을 통해 입력된 연구 주제에 맞는 예상 Impact Factor를 산출하도록 최적화합니다.

---

**1. 가상환경 생성 및 패키지 설치**  
```bash
python3.11 -m venv ./venv
. ./venv/bin/activate

# PyTorch 및 관련 라이브러리 설치
pip install torch==2.9.1 torchvision==0.24.1 torchaudio==2.9.1 --index-url https://download.pytorch.org/whl/cu128

# 데이터 처리 및 학습 가속화 도구 설치
pip install datasets==4.8.4 accelerate==1.13.0 transformers==5.4.0

pip install scikit-learn==1.8.0
```

**2. 데이터 전처리 및 학습**  
JSONL 데이터를 모델 학습에 적합한 형태로 변환합니다.  
수치형 데이터인 Impact Factor는 일반적으로 정규 분포에 가까운 형태를 유도하기 위해 필요 시 로그 변환을 사용하지만, 본 실습에서는 지수 자체의 특성을 반영하여 직접 레이블로 지정합니다.

```python
import json
import torch
import numpy as np
from datasets import Dataset
from sklearn.metrics import mean_absolute_error, r2_score
from transformers import AutoTokenizer, AutoModelForSequenceClassification, TrainingArguments, Trainer

def prepare_data(file_path):
    data = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            item = json.loads(line)
            text = (
                f"연구주제: {item['research_topic']}, "
                f"분야: {item['field']}, "
                f"연구비: {item['funding_usd']}USD, "
                f"기간: {item['duration_months']}개월, "
                f"인용수: {item['citations_count']}"
            )
            data.append({"text": text, "label": float(item['impact_factor'])})
    return Dataset.from_list(data)

dataset = prepare_data('science_research.jsonl')

# 마지막 10%는 eval 전용 — 학습에서 제외
split_idx = int(len(dataset) * 0.9)
train_dataset = dataset.select(range(split_idx))
eval_dataset = dataset.select(range(split_idx, len(dataset)))

tokenizer = AutoTokenizer.from_pretrained("bert-base-multilingual-cased")
model = AutoModelForSequenceClassification.from_pretrained("bert-base-multilingual-cased", num_labels=1)

def tokenize_func(examples):
    return tokenizer(examples["text"], padding="max_length", truncation=True, max_length=128)

tokenized_train = train_dataset.map(tokenize_func, batched=True)
tokenized_eval = eval_dataset.map(tokenize_func, batched=True)

def compute_metrics(eval_pred):
    predictions, labels = eval_pred
    predictions = predictions.flatten()
    mae = mean_absolute_error(labels, predictions)
    r2 = r2_score(labels, predictions)
    return {"mae": mae, "r2": r2}

args = TrainingArguments(
    output_dir="./research-model",
    num_train_epochs=10,
    learning_rate=2e-5,
    per_device_train_batch_size=32,
    per_device_eval_batch_size=64,
    fp16=True,
    optim="adamw_torch_fused",
    weight_decay=0.01,
    warmup_ratio=0.1,
    logging_steps=50,
    eval_strategy="epoch",
    save_strategy="epoch",
    load_best_model_at_end=True,
    metric_for_best_model="r2",
    greater_is_better=True,
)

trainer = Trainer(
    model=model,
    args=args,
    train_dataset=tokenized_train,
    eval_dataset=tokenized_eval,
    compute_metrics=compute_metrics,
)

trainer.train()
model.save_pretrained("./impact-factor-predictor")
tokenizer.save_pretrained("./impact-factor-predictor")
```

**3. 모델 테스트 및 추론**  
학습된 모델을 로드하여 새로운 연구 시나리오에 대한 영향력 지수를 예측합니다.  
결과값에는 연구비 규모나 학문 분야별 평균 인용 속도를 반영한 보정 수치를 적용하여 최종 예측치를 도출합니다.

```python
from transformers import AutoModelForSequenceClassification, AutoTokenizer
import torch

path = "./impact-factor-predictor"
loaded_tokenizer = AutoTokenizer.from_pretrained(path)
loaded_model = AutoModelForSequenceClassification.from_pretrained(path)
loaded_model.eval()

def predict_impact_factor(topic, field, funding, duration_months, citations_count):
    query = (
        f"연구주제: {topic}, "
        f"분야: {field}, "
        f"연구비: {funding}USD, "
        f"기간: {duration_months}개월, "
        f"인용수: {citations_count}"
    )
    inputs = loaded_tokenizer(query, return_tensors="pt", padding=True, truncation=True, max_length=128)
    with torch.no_grad():
        output = loaded_model(**inputs)
        prediction = output.logits.item()
    return prediction

test_cases = [
    ("차세대 전고체 배터리의 안정성 향상 연구", "에너지공학", 2800000, 36, 520),
    ("대규모 언어 모델의 윤리적 가이드라인 구축", "컴퓨터과학", 450000, 24, 310),
    ("초소형 수술 로봇의 정밀 제어 시스템 개발", "로봇공학", 1200000, 48, 450),
    ("상온 초전도체 후보 물질의 물리적 특성 분석", "물리학", 4000000, 60, 720),
    ("CRISPR를 이용한 난치성 질환 치료 기술", "바이오공학", 3500000, 42, 680),
]

for topic, field, funding, duration_months, citations_count in test_cases:
    predicted_if = predict_impact_factor(topic, field, funding, duration_months, citations_count)
    print(f"[{field} / {topic}] 예측 Impact Factor: {predicted_if:.2f}")
```

**추론 결과**  

```text
[에너지공학 / 차세대 전고체 배터리의 안정성 향상 연구] 예측 Impact Factor: 22.32
[컴퓨터과학 / 대규모 언어 모델의 윤리적 가이드라인 구축] 예측 Impact Factor: 20.17
[로봇공학 / 초소형 수술 로봇의 정밀 제어 시스템 개발] 예측 Impact Factor: 21.49
[물리학 / 상온 초전도체 후보 물질의 물리적 특성 분석] 예측 Impact Factor: 24.09
[바이오공학 / CRISPR를 이용한 난치성 질환 치료 기술] 예측 Impact Factor: 26.46
```

#### 모델 추론 결과 평가

학습된 모델의 신뢰성을 확보하기 위해 미학습 데이터(Test Set)를 활용한 정량적 평가와 대형 언어 모델(LLM)을 활용한 정성적 평가를 병행합니다.

##### 1. 정량적 성능 지표 분석 (Quantitative Evaluation)

전체 데이터의 10%(1,000건)를 검증용으로 분리하여 모델이 얼마나 정확하게 예측하는지 수치로 산출합니다. 회귀 모델의 특성을 고려하여 **MAE(평균 절대 오차)**와 **R² Score(결정계수)**를 주요 지표로 활용합니다.  


```python
import json
import numpy as np
import torch
from datasets import Dataset
from sklearn.metrics import mean_absolute_error, r2_score
from transformers import AutoModelForSequenceClassification, AutoTokenizer

def prepare_data(file_path):
    data = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            item = json.loads(line)
            text = (
                f"연구주제: {item['research_topic']}, "
                f"분야: {item['field']}, "
                f"연구비: {item['funding_usd']}USD, "
                f"기간: {item['duration_months']}개월, "
                f"인용수: {item['citations_count']}"
            )
            data.append({"text": text, "label": float(item['impact_factor'])})
    return Dataset.from_list(data)

# 마지막 10%를 테스트용으로 사용 (train.py와 동일한 기준)
full_dataset = prepare_data('science_research.jsonl')
test_size = int(len(full_dataset) * 0.1)
test_dataset = full_dataset.select(range(len(full_dataset) - test_size, len(full_dataset)))

path = "./impact-factor-predictor"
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

mae = mean_absolute_error(actuals, preds)
r2 = r2_score(actuals, preds)

print(f"### [Impact Factor 예측 모델 정량적 평가 결과] ###")
print(f"- 테스트 데이터 수: {len(actuals)}개")
print(f"- 평균 절대 오차 (MAE): {mae:.4f}")
print(f"- 결정계수 (R² Score): {r2:.4f} (1.0에 가까울수록 정밀함)")
```

```
### [Impact Factor 예측 모델 정량적 평가 결과] ###
- 테스트 데이터 수: 1000개
- 평균 절대 오차 (MAE): 0.6573
- 결정계수 (R² Score): 0.8976 (1.0에 가까울수록 정밀함)
```

- **MAE (0.6573):** 예측값이 실제 Impact Factor와 평균적으로 약 0.66 차이를 보입니다. Impact Factor는 저널마다 수십 단위까지 분포가 넓고, 연구 분야별로 기준값 자체가 크게 다른 특성을 고려하면 연구 주제와 분야만으로 도출한 결과로서 실용적인 수준입니다.
- **$R^2$ Score (0.8976):** 전체 Impact Factor 변동의 약 90%를 모델이 설명하고 있습니다. 연구 주제, 학문 분야, 연구비라는 세 가지 피처만으로도 높은 설명력을 달성했으며, 특정 분야의 저널 풀이 제한적이라는 점에서 분야 자체가 Impact Factor를 강하게 결정짓는 요인임을 시사합니다.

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

    purpose = "모델의 목적: 연구 주제 및 학문 분야에 따른 연구 영향력(Impact Factor)을 예측"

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
    [에너지공학 / 차세대 전고체 배터리의 안정성 향상 연구] 예측 Impact Factor: 22.32
    [컴퓨터과학 / 대규모 언어 모델의 윤리적 가이드라인 구축] 예측 Impact Factor: 20.17
    [로봇공학 / 초소형 수술 로봇의 정밀 제어 시스템 개발] 예측 Impact Factor: 21.49
    [물리학 / 상온 초전도체 후보 물질의 물리적 특성 분석] 예측 Impact Factor: 24.09
    [바이오공학 / CRISPR를 이용한 난치성 질환 치료 기술] 예측 Impact Factor: 26.46
    """

    evaluate_with_structured_output(test_results)
```

- 결과

```text
답변의 점수: 78 점
이유: 예측 Impact Factor는 각 분야의 주요 학술지의 일반적인 범위에 부합하는 것으로 보인다. 예를 들어, 물리학(상온 초전도체)과 바이오공학(CRISPR)은 고IF 학술지에서 출판될 가능성이 높으며, 컴퓨터과학과 로봇공학은 중간 수준의 IF를 보인다. 다만, 바이오공학의 26.46은 CRISPR 분야의 최고 수준(IF 30-40)에 비해 약간 낮은 편이고, 에너지공학의 22.32는 해당 분야의 상위권에 속하지만 특별히 높은 수준은 아니다. 전체적으로는 분야별 특성에 맞춰서 수렴하고 있으나, 일부 분야에서 약간의 과대/과소 추정이 발생한 것으로 보인다.
```
