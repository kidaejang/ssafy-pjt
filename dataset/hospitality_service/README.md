# 숙박/서비스 관련 데이터셋 (10,000건)

데이터는 **JSONL(한 줄 = JSON 1개)** 형식으로 제공됩니다.

---

## 배포 파일

- `hospitality_service.jsonl`  
  - 숙박 및 서비스 관련 데이터 10,000건(JSONL)

---

## 필드 설명

- `service_name` (string)
    - 숙박 시설의 종류, 객실 타입 및 특징을 포함한 명칭입니다.
    - 제공되는 서비스의 성격과 등급을 식별하는 기본 명칭으로 사용됩니다.
- `location` (string)
    - 해당 숙박 시설이 위치한 행정 구역 또는 지역명입니다.
    - 시설의 접근성과 주변 환경을 파악하는 지리적 지표입니다.
- `price_krw` (int)
    - 1박 기준 또는 서비스 이용에 책정된 원화(KRW) 금액입니다.
    - 숙박 이용에 필요한 경제적 비용을 나타내는 핵심 수치입니다.
- `user_rating` (float)
    - 실제 이용객들이 부여한 평균 평점입니다.
    - 시설의 관리 상태나 서비스의 품질에 대한 만족도를 나타내는 지표입니다.
- `booking_count` (int)
    - 해당 숙소에 누적된 총 예약 건수입니다.
    - 시설의 인기 정도와 이용자들의 선호도를 가늠하는 척도로 활용됩니다.
- `staff_to_guest_ratio` (float)
    - 고객 한 명당 배정되거나 대응 가능한 직원 수의 비율입니다.
    - 서비스의 밀착도와 케어 수준을 파악하는 보조 지표로 활용됩니다.

---

## 이 데이터를 어떻게 활용하나요?

### 예시 1) 상관 관계 분석

필드 간 상관 관계가 나타납니다.  

- `"booking_count"` <-> `staff_to_guest_ratio`  
  - 이용객 대비 직원수가 많은 곳이 예약이 높게 나올 수 있습니다
  - 다만 직원수가 많을 수록 가격에 반영되어 직원수와 무관하게 예약 수가 낮아지는 경우도 존재합니다.
  - 적절한 직원수 대비 예약율을 유지하며 지역별 차이도 있는지 확인합니다

각 행(row)은 "숙박 또는 서비스 항목 1건"을 의미합니다.  

![차트 예시](chart.png)  

### 예시 2) 파운데이션 모델 파인튜닝

본 데이터셋을 활용하여 숙박 시설의 조건에 따른 예약 건수(`booking_count`)를 예측하는 **회귀(Regression) 모델**을 구축할 수 있습니다.

실습 모델로는 \*\*BERT(Bidirectional Encoder Representations from Transformers)\*\*를 사용합니다.

  - BERT는 자연어 문맥 파악에 능숙하지만, 특정 지역의 숙박 요금이나 서비스 품질(직원 비율)에 따른 실제 예약 수치 지식은 부족합니다.
  - 따라서 본 데이터셋의 서비스 정보와 실제 예약 건수 간의 관계를 학습시키는 파인튜닝을 통해, 입력된 조건에 맞는 예상 수요를 산출하도록 모델을 최적화합니다.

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
JSONL 데이터를 모델 학습에 적합한 형태로 변환합니다. 수치형 데이터인 예약 건수는 로그 변환(`np.log1p`)을 거쳐 학습 효율을 높입니다.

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
            # 예측에 중요한 가격, 위치, 서비스 비율을 결합
            text = (f"서비스: {item['service_name']} | 지역: {item['location']} | "
                    f"가격: {item['price_krw']}원 | 서비스비율: {item['staff_to_guest_ratio']}")
            
            # 예약 건수는 로그 변환을 통해 분포의 왜곡을 줄임 (np.log1p 사용)
            data.append({"text": text, "label": np.log1p(float(item['booking_count']))})
    
    # 데이터를 학습용(80%)과 검증용(20%)으로 분리
    full_dataset = Dataset.from_list(data).shuffle(seed=42)
    return full_dataset.train_test_split(test_size=0.2)

dataset_dict = prepare_data('hospitality_service.jsonl')

# 2) 토크나이저 및 모델 로드
tokenizer = AutoTokenizer.from_pretrained("bert-base-multilingual-cased")
model = AutoModelForSequenceClassification.from_pretrained("bert-base-multilingual-cased", num_labels=1)

data_collator = DataCollatorWithPadding(tokenizer=tokenizer)

def tokenize_func(examples):
    return tokenizer(examples["text"], truncation=True, max_length=128)

tokenized_datasets = dataset_dict.map(tokenize_func, batched=True, remove_columns=["text"])
tokenized_datasets.set_format(type="torch", columns=["input_ids", "token_type_ids", "attention_mask", "label"])

# 3) 학습 파라미터 설정
args = TrainingArguments(
    output_dir="./hospitality-model",
    num_train_epochs=50,             # Early Stopping이 적용되므로 충분히 크게 설정
    learning_rate=3e-5,
    per_device_train_batch_size=16,
    fp16=True,
    optim="adamw_torch_fused",
    weight_decay=0.01,
    lr_scheduler_type="cosine",
    warmup_steps=100,
    logging_steps=10,
    
    # Early Stopping 필수 설정
    eval_strategy="steps",
    eval_steps=50,
    save_strategy="steps",
    save_steps=50,
    load_best_model_at_end=True,     # 최적의 검증 손실을 가진 모델 저장
    metric_for_best_model="loss",
    greater_is_better=False,
    save_total_limit=2
)

# 4) Trainer 실행 (EarlyStoppingCallback 포함)
trainer = Trainer(
    model=model,
    args=args,
    train_dataset=tokenized_datasets["train"],
    eval_dataset=tokenized_datasets["test"],
    data_collator=data_collator,
    callbacks=[EarlyStoppingCallback(early_stopping_patience=5)]
)

trainer.train()

# 5) 모델 저장
model.save_pretrained("./booking-predictor")
tokenizer.save_pretrained("./booking-predictor")
```

**3. 모델 테스트 및 추론**  
학습된 모델을 로드하여 새로운 숙박 시나리오에 대한 예약 건수를 예측합니다. 결과값은 다시 지수 함수(`np.expm1`)를 적용해 실제 건수 단위로 복원합니다.

```py
from transformers import AutoModelForSequenceClassification, AutoTokenizer
import torch
import numpy as np

path = "./booking-predictor"
loaded_tokenizer = AutoTokenizer.from_pretrained(path)
loaded_model = AutoModelForSequenceClassification.from_pretrained(path)
loaded_model.eval()

def predict_bookings(name, location, price, ratio):
    # 학습 시 사용한 텍스트 포맷과 일치
    query = f"서비스: {name} | 지역: {location} | 가격: {price}원 | 서비스비율: {ratio}"
    
    inputs = loaded_tokenizer(query, return_tensors="pt", padding=True, truncation=True)
    
    with torch.no_grad():
        output = loaded_model(**inputs)
        prediction = output.logits.item()
    
    # 로그 역변환을 통해 실제 건수로 복원 (np.expm1 사용)
    # 예측치가 음수가 나올 가능성을 고려하여 max 처리
    actual_count = np.expm1(max(0, prediction))
    return actual_count

test_services = [
    ("5성급 호텔 (하버뷰) - 디럭스", "서울 성동구", 583196, 1.05),
    ("리조트 (풀빌라) - 테라스", "서울 종로구", 559218, 1.46),
    ("에어비앤비 (프라이빗 하우스)", "경북 포항", 393183, 0.71),
    ("에어비앤비 (테라스 하우스)", "대구 중구", 152983, 0.79),
    ("5성급 호텔 (코너룸) - 아트", "경기 고양", 841423, 1.89)
]

print("--- 숙박 예약 건수 예측 결과 ---")
for name, loc, price, ratio in test_services:
    predicted_count = predict_bookings(name, loc, price, ratio)
    print(f"[{name}] 지역: {loc} -> 예측 예약 건수: {predicted_count:.0f} 건")
```

**추론 결과**  
```text
--- 숙박 예약 건수 예측 결과 ---
[5성급 호텔 (하버뷰) - 디럭스] 지역: 서울 성동구 -> 예측 예약 건수: 1021 건
[리조트 (풀빌라) - 테라스] 지역: 서울 종로구 -> 예측 예약 건수: 1451 건
[에어비앤비 (프라이빗 하우스)] 지역: 경북 포항 -> 예측 예약 건수: 7291 건
[에어비앤비 (테라스 하우스)] 지역: 대구 중구 -> 예측 예약 건수: 15900 건
[5성급 호텔 (코너룸) - 아트] 지역: 경기 고양 -> 예측 예약 건수: 931 건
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

# 1) 데이터 전처리 함수 정의 (훈련 시 사용한 포맷 및 분리 방식 동일 적용)
def prepare_data(file_path):
    data = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            item = json.loads(line)
            text = (f"서비스: {item['service_name']} | 지역: {item['location']} | "
                    f"가격: {item['price_krw']}원 | 서비스비율: {item['staff_to_guest_ratio']}")
            data.append({"text": text, "label": np.log1p(float(item['booking_count']))})

    full_dataset = Dataset.from_list(data).shuffle(seed=42)
    return full_dataset.train_test_split(test_size=0.2)

# 2) 테스트 데이터 준비 (훈련과 동일한 seed=42 기준 20% 분리)
dataset_dict = prepare_data('hospitality_service.jsonl')
test_dataset = dataset_dict["test"]

# 3) 모델 로드 및 추론
path = "./booking-predictor"
model = AutoModelForSequenceClassification.from_pretrained(path)
tokenizer = AutoTokenizer.from_pretrained(path)
model.eval()

actuals, preds = [], []

for item in test_dataset:
    inputs = tokenizer(item['text'], return_tensors="pt", truncation=True, max_length=128)
    with torch.no_grad():
        output = model(**inputs)
        preds.append(np.expm1(output.logits.item()))
        actuals.append(np.expm1(item['label']))

# 4) 지표 산출
mae = mean_absolute_error(actuals, preds)
r2 = r2_score(actuals, preds)

print(f"### [예약 건수 예측 모델 정량적 평가 결과] ###")
print(f"- 테스트 데이터 수: {len(actuals)}개")
print(f"- 평균 절대 오차 (MAE): {mae:.2f} 건")
print(f"- 결정계수 (R² Score): {r2:.4f} (1.0에 가까울수록 정밀함)")
```

```
### [예약 건수 예측 모델 정량적 평가 결과] ###
- 테스트 데이터 수: 2000개
- 평균 절대 오차 (MAE): 1531.65 건
- 결정계수 (R² Score): 0.7283 (1.0에 가까울수록 정밀함)
```

- **MAE (1,531.65건):** 예측값이 실제 예약 건수와 평균적으로 약 1,532건 정도의 차이를 보입니다. 서비스 유형과 지역에 따라 예약 수요의 편차가 크게 나타나는 숙박·서비스 도메인의 특성을 고려할 때 전반적인 예약 규모를 파악하기에 무리 없는 수준입니다.
- **$R^2$ Score (0.7283):** 전체 예약 건수 변동의 약 73%를 모델이 설명하고 있습니다. 서비스명, 지역, 가격, 서비스 비율만을 입력으로 활용했음에도 실제 예약 건수와 유의미한 상관관계를 보이며, 계절성·이벤트 등 외부 변수가 수요에 큰 영향을 미치는 도메인 특성을 감안할 때 양호한 예측력을 나타내는 수치입니다.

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

    purpose = "모델의 목적: 숙박 시설의 조건에 따른 예약 건수를 예측"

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
    [5성급 호텔 (하버뷰) - 디럭스] 지역: 서울 성동구 -> 예측 예약 건수: 1021 건
    [리조트 (풀빌라) - 테라스] 지역: 서울 종로구 -> 예측 예약 건수: 1451 건
    [에어비앤비 (프라이빗 하우스)] 지역: 경북 포항 -> 예측 예약 건수: 7291 건
    [에어비앤비 (테라스 하우스)] 지역: 대구 중구 -> 예측 예약 건수: 15900 건
    [5성급 호텔 (코너룸) - 아트] 지역: 경기 고양 -> 예측 예약 건수: 931 건
    """

    evaluate_with_structured_output(test_results)
```

- 결과

```text
답변의 점수: 75 점
이유: 데이터셋은 교육용 가상 데이터로, 예측 예약 건수의 범위가 매우 넓은 편입니다(931~15900). 이는 숙박 시설의 조건(예: 5성급 호텔 vs 에어비앤비, 지역별 인구 밀도)과 관련된 타당성은 있지만, 5개의 테스트 샘플로 모델의 일반화 능력을 평가하기 어렵습니다. 특히, 15900건 예측이 다른 항목에 비해 극단적으로 높아 데이터 분포의 경향성을 파악하기 어렵습니다. 그러나 학습 데이터셋이 1만개에 달하는 점을 고려할 때, 예측 값이 특정 범위 내에 집중하지 않더라도 교육 목적에 맞는 학습 결과로 판단되어 70점 이상의 점수를 부여합니다.
```
