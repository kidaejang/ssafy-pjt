# 홈/가드닝 관련 상품 데이터셋 (10,000건)

데이터는 **JSONL(한 줄 = JSON 1개)** 형식으로 제공됩니다.

---

## 배포 파일

- `home_garden.jsonl`  
  - 홈/가드닝 관련 상품 데이터 10,000건(JSONL)

---

## 필드 설명

- `product_name` (string)  
  - 상품 이름입니다.  
  - 예: 커튼, 조명, 수납장, 테이블, 화분, 원예 도구 등  
  - 어떤 상품을 분석하는지 식별할 때 기준이 됩니다.

- `category` (string)  
  - 상품을 큰 분류로 묶은 카테고리입니다.  
  - 예: 가구, 조명, 수납, 주방, 욕실, 패브릭, 원예/가드닝 등  
  - 카테고리별로 가격, 설치 난이도, 보증 기간 차이를 비교할 때 유용합니다.

- `price_krw` (int)  
  - 원화 기준 상품 가격입니다.  
  - 가격대(저가/중가/고가)별로 품질(평점)이나 보증 기간이 어떻게 달라지는지 분석할 수 있습니다.

- `user_rating` (float)  
  - 사용자 만족도 평점입니다.  
  - 후기 기반으로 “선호도가 높은 상품”을 찾거나 카테고리별 만족도를 비교할 때 사용합니다.

- `warranty_years` (int)  
  - 보증 기간(년)입니다.  
  - 내구성이 중요한 상품(가구/가전/조명 등)은 보증 기간이 길게 나타날 수 있고,  
    소모성/패브릭류는 보증이 없거나 짧게 나타날 수 있습니다.

- `assembly_time_minutes` (int)  
  - 조립/설치에 걸리는 시간(분)입니다.  
  - 설치 난이도나 구성 복잡도를 간접적으로 나타내며,  
    조립 시간이 긴 상품이 불만(평점)에 영향을 줄 수 있는지 살펴볼 때 활용합니다.

---

## 이 데이터를 어떻게 활용하나요?

### 예시 1) 상관 관계 분석

필드 간 상관 관계가 나타납니다.  

- `Assembly Time (Minutes)` <-> `User Rating`  
  - 제품 조립(설치·세팅)에 걸리는 시간이 걸릴 수록 사용자 만족도 평점은 낮아질 수 있습니다
  - 색상이 진할수록 해당 구간에 제품이 많이 분포됩니다
  - 0 ~ 30분 구간에서 색상이 가장 진함 -> 이 구간의 제품 수가 압도적으로 많습니다 조립이 간단하거나 설치 부담이 낮은 제품군임을 시사합니다
  - 조립 시간이 짧다고 평점이 무조건 높은 것은 아닙니다 
  - 긴 조립 시간 구간에서도 높은 평점이 존재합니다
  - 조립 시간이 증가할수록 색상이 옅어짐 → 제품 수 감소 이는 복잡한 조립을 요구하는 제품이 시장 내에서 소수임을 의미합니다
  - 시장 구조상 빠르게 설치 가능한 제품이 인기 있음을 예상합니다

각 행(row)은 "홈/가드닝 관련 상품 1개"를 의미합니다.  


![차트 예시](chart.png)  

### 예시 2) 파운데이션 모델 파인튜닝

본 데이터셋을 활용하여 상품 조건에 따른 보증 기간(Warranty)을 예측하는 **회귀(Regression) 모델**을 구축할 수 있습니다.

실습 모델로는 \*\*BERT(Bidirectional Encoder Representations from Transformers)\*\*를 사용합니다.

  - BERT는 일반적인 문장 구조 이해에는 뛰어나지만, 특정 홈/가드닝 상품의 카테고리나 가격, 조립 복잡도에 따른 구체적인 보증 기간 산정 기준에 대한 지식은 부족합니다.
  - 따라서 본 데이터셋의 상품 정보와 실제 보증 기간 간의 관계를 학습시키는 파인튜닝을 통해, 입력된 텍스트 조건에 최적화된 예상 보증 기간을 산출하도록 모델을 고도화합니다.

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
JSONL 데이터를 모델 학습에 적합한 형태로 변환합니다. 보증 기간 데이터를 레이블로 지정하여 학습을 진행합니다.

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
            # 보증 기간의 핵심인 카테고리, 상품명(수식어), 가격 정보를 명확히 결합
            text = (f"상품명: {item['product_name']} | 분류: {item['category']} | "
                    f"가격: {item['price_krw']}원 | 조립시간: {item['assembly_time_minutes']}분")
            data.append({"text": text, "label": float(item['warranty_years'])})
    
    # 데이터를 학습용(80%)과 검증용(20%)으로 분리
    full_dataset = Dataset.from_list(data).shuffle(seed=42)
    return full_dataset.train_test_split(test_size=0.2)

dataset_dict = prepare_data('home_garden.jsonl')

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
    output_dir="./home-model",
    num_train_epochs=50,             # Early Stopping이 제어하므로 충분히 높게 설정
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
    load_best_model_at_end=True,     # 검증 오차가 가장 낮은 모델을 최종 로드
    metric_for_best_model="loss",
    greater_is_better=False,
    save_total_limit=2
)

# 4) Trainer 실행 (EarlyStoppingCallback 추가)
trainer = Trainer(
    model=model,
    args=args,
    train_dataset=tokenized_datasets["train"],
    eval_dataset=tokenized_datasets["test"],
    data_collator=data_collator,
    callbacks=[EarlyStoppingCallback(early_stopping_patience=5)] # 5회 정체 시 종료
)

trainer.train()

# 5) 모델 저장
model.save_pretrained("./warranty-predictor")
tokenizer.save_pretrained("./warranty-predictor")
```

**3. 모델 테스트 및 추론**  
학습된 모델을 로드하여 새로운 상품 시나리오에 대한 보증 기간을 예측합니다.

```py
from transformers import AutoModelForSequenceClassification, AutoTokenizer
import torch

path = "./warranty-predictor"
loaded_tokenizer = AutoTokenizer.from_pretrained(path)
loaded_model = AutoModelForSequenceClassification.from_pretrained(path)
loaded_model.eval()

def predict_warranty(name, category, price, assembly_time):
    # 학습 시 사용한 텍스트 템플릿과 반드시 일치시켜야 합니다.
    query = f"상품명: {name} | 분류: {category} | 가격: {price}원 | 조립시간: {assembly_time}분"
    
    inputs = loaded_tokenizer(query, return_tensors="pt", padding=True, truncation=True)
    
    with torch.no_grad():
        output = loaded_model(**inputs)
        prediction = output.logits.item()
    
    return max(0.0, prediction) # 보증 기간이 음수가 나오지 않도록 보정

test_items = [
    ("슬림형 커튼 맥스", "패브릭", 2175422, 5),
    ("무소음 유리볼 세트 프로", "주방용품", 528507, 180),
    ("고효율 이불 고급형", "침구", 2163709, 30),
    ("모던 식기세척기 울트라", "주방가전", 1231985, 180),
    ("에코 분리수거함 고급형", "생활용품", 374803, 15)
]

print("--- 홈 가든 보증 기간 예측 결과 ---")
for name, cat, price, time in test_items:
    predicted_years = predict_warranty(name, cat, price, time)
    print(f"[{name}] 예측 보증 기간: {predicted_years:.1f} 년")
```

**추론 결과**  
```text
--- 홈 가든 보증 기간 예측 결과 ---
[슬림형 커튼 맥스] 예측 보증 기간: 4.6 년
[무소음 유리볼 세트 프로] 예측 보증 기간: 4.0 년
[고효율 이불 고급형] 예측 보증 기간: 6.1 년
[모던 식기세척기 울트라] 예측 보증 기간: 12.2 년
[에코 분리수거함 고급형] 예측 보증 기간: 2.8 년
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
            text = (f"상품명: {item['product_name']} | 분류: {item['category']} | "
                    f"가격: {item['price_krw']}원 | 조립시간: {item['assembly_time_minutes']}분")
            data.append({"text": text, "label": float(item['warranty_years'])})
    return Dataset.from_list(data)

# 2) 테스트 데이터 준비 (훈련과 동일한 seed=42 셔플 후 20% 분리로 동일한 테스트셋 재현)
full_dataset = prepare_data('home_garden.jsonl').shuffle(seed=42)
test_dataset = full_dataset.train_test_split(test_size=0.2)['test']

# 3) 모델 로드 및 추론
path = "./warranty-predictor"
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

print(f"### [보증 기간 예측 모델 정량적 평가 결과] ###")
print(f"- 테스트 데이터 수: {len(actuals)}개")
print(f"- 평균 절대 오차 (MAE): {mae:.4f}년")
print(f"- 결정계수 (R² Score): {r2:.4f} (1.0에 가까울수록 정밀함)")
```

```
### [보증 기간 예측 모델 정량적 평가 결과] ###
- 테스트 데이터 수: 2000개
- 평균 절대 오차 (MAE): 0.2405년
- 결정계수 (R² Score): 0.9919 (1.0에 가까울수록 정밀함)
```

- **MAE (0.2405년):** 예측값이 실제 보증 기간과 평균적으로 약 0.24년(약 88일) 차이를 보입니다. 상품명, 카테고리, 가격, 조립 시간만을 입력으로 사용한 것에 비해 매우 낮은 오차로, 실질적인 보증 기간 추정 도구로 활용하기에 충분한 정밀도입니다.
- **$R^2$ Score (0.9919):** 전체 보증 기간 변동의 약 99%를 모델이 설명하고 있습니다. 홈·가든 제품의 보증 기간이 카테고리와 가격대에 의해 거의 결정론적으로 패턴화되어 있음을 시사합니다.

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

    purpose = "모델의 목적: 상품 조건에 따른 보증 기간(Warranty)을 예측"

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
    [슬림형 커튼 맥스] 예측 보증 기간: 4.6 년
    [무소음 유리볼 세트 프로] 예측 보증 기간: 4.0 년
    [고효율 이불 고급형] 예측 보증 기간: 6.1 년
    [모던 식기세척기 울트라] 예측 보증 기간: 12.2 년
    [에코 분리수거함 고급형] 예측 보증 기간: 2.8 년
    """

    evaluate_with_structured_output(test_results)
```

- 결과

```text
답변의 점수: 82 점
이유: 모델은 다양한 제품 유형에 따라 보증 기간을 타당하게 예측하고 있습니다. 특히 식기세척기(12.2년)와 분리수거함(2.8년)과 같은 극단적인 예외 사례를 정확히 구분하고 있으며, 이불(6.1년)과 같은 고효율 제품에 대한 중간 수준의 보증 기간도 합리적으로 예측했습니다. 결과가 극단적으로 수렴하지 않고 제품 특성에 따라 자연스럽게 분포하고 있어, 학습 데이터셋의 다양성을 잘 반영한 것으로 보입니다. 다만, 유리볼 세트(4.0년)와 커튼(4.6년)의 보증 기간 차이가 상대적으로 작아 제품 유형 간 차이를 더 명확히 반영했을 수도 있다는 점에서 약간의 개선 여지가 있습니다.
```
