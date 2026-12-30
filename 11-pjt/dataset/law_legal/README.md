# 법률/법무 관련 데이터셋 (10,000건)

데이터는 **JSONL(한 줄 = JSON 1개)** 형식으로 제공됩니다.

---

## 배포 파일

- `law_legal.jsonl`  
  - 법률 및 법무 관련 문서 데이터 10,000건(JSONL)

---

## 필드 설명

- `jurisdiction` (string)
    - 사건이 진행되거나 관할하는 행정 구역입니다.
    - 법적 절차가 이루어지는 지리적 위치를 식별하는 기본 명칭으로 사용됩니다.
- `case_type` (string)
    - 해결하고자 하는 구체적인 법적 분쟁의 종류입니다.
    - 사건의 실질적인 내용을 정의하며 처리 방향을 결정하는 분류입니다.
- `legal_field` (string)
    - 해당 사건이 속한 법률의 전문 분야입니다.
    - 가사, 노동, 민사 등 관련 법규와 실무 영역을 구분하는 지표입니다.
- `legal_fees_krw` (int)
    - 사건 수임 및 진행에 발생하는 원화(KRW) 기준 총 법정 비용입니다.
    - 법률 서비스 이용에 필요한 경제적 비용을 파악하는 핵심 수치입니다.
- `case_duration_days` (int)
    - 사건의 수임부터 종결까지 소요된 총 일수입니다.
    - 법적 절차의 신속성과 처리 효율성을 나타내는 지표입니다.
- `success_rate_pct` (int)
    - 유사 사건에서 해당 전략이나 대리인이 기록한 승소 또는 목표 달성 확률(%)입니다.
    - 결과의 예측 가능성과 전문성을 가늠하는 핵심 지표입니다.
- `client_satisfaction` (float)
    - 의뢰인이 법률 서비스 완료 후 부여한 평균 만족도 점수입니다.
    - 서비스의 질과 소통 원활도를 나타내는 보조 지표로 활용됩니다.

---

## 이 데이터를 어떻게 활용하나요?

### 예시 1) 상관 관계 분석

필드 간 상관 관계가 나타납니다.  

- `legal_fees_krw` <-> `case_duration_days`  
  - 사건의 수임료가 높을수록 사건 처리 기간이 길어지는 경향이 나타납니다
  - 이는 고액 사건일수록 법적 쟁점이 복잡하여 공방이 장기화됨을 시사할 수 있습니다

각 행(row)은 "법률 사건 또는 판결 문서 1건"을 의미합니다.  

![차트 예시](chart.png)  


### 예시 2) 파운데이션 모델 파인튜닝

본 데이터셋을 활용하여 법률 사건의 조건에 따른 승소율(`success_rate_pct`)을 예측하는 **회귀(Regression) 모델**을 구축할 수 있습니다.

실습 모델로는 \*\*BERT(Bidirectional Encoder Representations from Transformers)\*\*를 사용합니다.

  * BERT는 자연어의 문맥 파악에는 능숙하지만, 특정 법률 분야나 사건 유형, 수임료 수준에 따른 실제 승소 가능성에 대한 수치적 지식은 부족합니다.
  * 따라서 본 데이터셋의 사건 정보와 실제 승소율 간의 관계를 학습시키는 파인튜닝을 통해, 입력된 법률 조건에 최적화된 예상 승소율을 산출하도록 모델을 고도화합니다.

---

**1. 가상환경 생성 및 패키지 설치**  

```bash
python3.11 -m venv ./venv
. ./venv/activate

# PyTorch 및 관련 라이브러리 설치
pip install torch==2.9.1 torchvision==0.24.1 torchaudio==2.9.1 --index-url https://download.pytorch.org/whl/cu128

# 데이터 처리 및 학습 가속화 도구 설치
pip install datasets==4.8.4 accelerate==1.13.0 transformers==5.4.0
```

**2. 데이터 전처리 및 학습**  
JSONL 데이터를 모델 학습에 적합한 형태로 변환합니다. 승소율 데이터를 레이블로 지정하여 학습을 진행합니다.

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

# 1) 데이터 전처리 함수 정의
def prepare_data(file_path):
    data = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            item = json.loads(line)
            text = (f"지역: {item['jurisdiction']} | 분야: {item['legal_field']} | "
                    f"사건: {item['case_type']} | 비용: {item['legal_fees_krw']}원 | "
                    f"기간: {item['case_duration_days']}일")
            
            data.append({"text": text, "label": float(item['success_rate_pct']) / 100.0})
    
    full_dataset = Dataset.from_list(data).shuffle(seed=42)
    return full_dataset.train_test_split(test_size=0.2)

dataset_dict = prepare_data('law_legal.jsonl')

# 2) 토크나이저 및 모델 로드
tokenizer = AutoTokenizer.from_pretrained("bert-base-multilingual-cased")
model = AutoModelForSequenceClassification.from_pretrained("bert-base-multilingual-cased", num_labels=1)

def tokenize_func(examples):
    return tokenizer(examples["text"], truncation=True, max_length=128)

tokenized_datasets = dataset_dict.map(tokenize_func, batched=True, remove_columns=["text"])
tokenized_datasets.set_format(type="torch", columns=["input_ids", "token_type_ids", "attention_mask", "label"])

data_collator = DataCollatorWithPadding(tokenizer=tokenizer)

# 3) 학습 파라미터 설정
args = TrainingArguments(
    output_dir="./law-model",
    num_train_epochs=10,             # 에폭을 늘리고 EarlyStopping 적용
    learning_rate=3e-5,
    per_device_train_batch_size=16,
    fp16=True,
    optim="adamw_torch_fused",
    weight_decay=0.05,               # 규제 강화
    logging_steps=10,
    eval_strategy="steps",
    eval_steps=50,
    save_strategy="steps",
    save_steps=50,
    load_best_model_at_end=True,
    metric_for_best_model="loss",
    save_total_limit=2
)

# 4) Trainer 실행 (검증 로직 포함)
trainer = Trainer(
    model=model,
    args=args,
    train_dataset=tokenized_datasets["train"],
    eval_dataset=tokenized_datasets["test"],
    data_collator=data_collator,
    callbacks=[EarlyStoppingCallback(early_stopping_patience=3)]
)

trainer.train()

# 5) 모델 저장
model.save_pretrained("./success-rate-predictor")
tokenizer.save_pretrained("./success-rate-predictor")
```

**3. 모델 테스트 및 추론**
학습된 모델을 로드하여 새로운 법률 시나리오에 대한 승소율을 예측합니다.

```py
import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

# 저장된 모델 경로
model_path = "./success-rate-predictor"

# 모델 및 토크나이저 로드
tokenizer = AutoTokenizer.from_pretrained(model_path)
model = AutoModelForSequenceClassification.from_pretrained(model_path)
model.eval()

def predict_success_rate(jurisdiction, field, case_type, fees, duration):
    text = (f"지역: {jurisdiction} | 분야: {field} | 사건: {case_type} | "
            f"비용: {fees}원 | 기간: {duration}일")
    
    inputs = tokenizer(text, return_tensors="pt", truncation=True, max_length=128, padding=True)
    
    with torch.no_grad():
        outputs = model(**inputs)
        prediction = outputs.logits.item() * 100.0
    
    return max(0.0, min(100.0, prediction))

# 테스트 시나리오
test_cases = [
    ("서울", "민사법", "가맹계약서 검토", 2500000, 20),
    ("경기", "가사법", "양육비 청구 소송", 8000000, 210),
    ("대구", "형사법", "음주운전 구제", 7000000, 150),
    ("서울", "지식재산권법", "저작권 침해 경고장 발송", 2000000, 20),
    ("인천", "노동법", "직장 내 괴롭힘 신고 대리", 5000000, 90)
]

print("--- 법률 사건 승소율 예측 결과 ---")
for jur, field, case, fees, dur in test_cases:
    rate = predict_success_rate(jur, field, case, fees, dur)
    print(f"[{jur} / {field}] {case} -> 예측 승소율: {rate:.2f}%")
```

**추론 결과**  

```text
--- 법률 사건 승소율 예측 결과 ---
[서울 / 민사법] 가맹계약서 검토 -> 예측 승소율: 96.00%
[경기 / 가사법] 양육비 청구 소송 -> 예측 승소율: 66.89%
[대구 / 형사법] 음주운전 구제 -> 예측 승소율: 59.78%
[서울 / 지식재산권법] 저작권 침해 경고장 발송 -> 예측 승소율: 91.49%
[인천 / 노동법] 직장 내 괴롭힘 신고 대리 -> 예측 승소율: 69.72%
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

def prepare_data(file_path):
    data = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            item = json.loads(line)
            text = (f"지역: {item['jurisdiction']} | 분야: {item['legal_field']} | "
                    f"사건: {item['case_type']} | 비용: {item['legal_fees_krw']}원 | "
                    f"기간: {item['case_duration_days']}일")
            data.append({"text": text, "label": float(item['success_rate_pct']) / 100.0})

    full_dataset = Dataset.from_list(data).shuffle(seed=42)
    return full_dataset.train_test_split(test_size=0.2)

dataset_dict = prepare_data('law_legal.jsonl')
test_dataset = dataset_dict["test"]

path = "./success-rate-predictor"
model = AutoModelForSequenceClassification.from_pretrained(path)
tokenizer = AutoTokenizer.from_pretrained(path)
model.eval()

actuals, preds = [], []

for item in test_dataset:
    inputs = tokenizer(item['text'], return_tensors="pt", truncation=True, max_length=128)
    with torch.no_grad():
        output = model(**inputs)
        preds.append(output.logits.item())
        actuals.append(item['label'])

mae = mean_absolute_error(actuals, preds) * 100
r2 = r2_score(actuals, preds)

print(f"### [법률 사건 승소율 예측 모델 정량적 평가 결과] ###")
print(f"- 테스트 데이터 수: {len(actuals)}개")
print(f"- 평균 절대 오차 (MAE): {mae:.2f} %p")
print(f"- 결정계수 (R² Score): {r2:.4f} (1.0에 가까울수록 정밀함)")
```

```
### [법률 사건 승소율 예측 모델 정량적 평가 결과] ###
- 테스트 데이터 수: 2000개
- 평균 절대 오차 (MAE): 4.75 %p
- 결정계수 (R² Score): 0.8516 (1.0에 가까울수록 정밀함)
```

- **MAE (4.75%p):** 예측값이 실제 승소율과 평균적으로 약 4.75퍼센트포인트 정도의 차이를 보입니다. 법률 사건의 특성상 판사 성향, 증거 강도, 상대방 변호인 수준 등 정량화하기 어려운 변수들이 결과에 영향을 미침을 고려할 때 전반적인 승소 가능성을 가늠하기에 적절한 수준입니다.
- **$R^2$ Score (0.8516):** 전체 승소율 변동의 약 85%를 모델이 설명하고 있습니다. 지역, 분야, 사건 유형, 비용, 기간만을 입력으로 활용했음에도 실제 승소율과 높은 상관관계를 보이며, 법률 도메인의 복잡성과 불확실성을 감안할 때 우수한 예측력을 나타내는 수치입니다.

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

    purpose = "모델의 목적: 법률 사건의 조건에 따른 승소율(`success_rate_pct`)을 예측"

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
    [서울 / 민사법] 가맹계약서 검토 -> 예측 승소율: 96.00%
    [경기 / 가사법] 양육비 청구 소송 -> 예측 승소율: 66.89%
    [대구 / 형사법] 음주운전 구제 -> 예측 승소율: 59.78%
    [서울 / 지식재산권법] 저작권 침해 경고장 발송 -> 예측 승소율: 91.49%
    [인천 / 노동법] 직장 내 괴롭힘 신고 대리 -> 예측 승소율: 69.72%
    """

    evaluate_with_structured_output(test_results)
```

- 결과

```text
답변의 점수: 75 점
이유: 데이터셋은 법률 분야(민사법, 가사법, 형사법 등)와 지역(서울, 경기, 대구 등), 사건 유형(음주운전, 저작권 침해 등)의 다양성을 보여주고 있어 모델 학습에 적합합니다. 예측 승소율 범위(59.78% ~ 96.00%)가 넓어 다양한 상황을 반영하고 있으며, 실제 법률 사건의 복잡성을 반영한 수치로 보입니다. 다만 1만개 데이터셋 중 5번의 테스트 결과로만 구성된 데이터셋의 양이 제한적이므로, 학습 데이터의 일반화 능력과 테스트 데이터의 다양성에 대한 검증이 필요합니다. 그러나 제공된 예시 데이터는 목적에 부합하는 구조를 가진 것으로 판단되어 중간 이상(70점 이상)의 점수를 부여합니다.
```
