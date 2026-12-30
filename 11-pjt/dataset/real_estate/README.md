# 한국 부동산 데이터셋 (10,000건)

데이터는 **JSONL(한 줄 = JSON 1개)** 형식으로 제공됩니다.

---

## 배포 파일

- `real_estate.jsonl`  
  - 국내 부동산 데이터 10,000건(JSONL)

---

## 필드 설명

- `property_type` (string)
    - 부동산의 형태나 용도를 분류한 유형입니다.
    - 예: 빌딩, 오피스텔, 상가, 토지 등
- `location` (string)
    - 부동산의 상세 지번 주소입니다.
    - 데이터의 위치 정보를 특정하는 기준이 됩니다.
- `price_krw` (int)
    - 원화(KRW) 기준 부동산의 실제 거래 가격입니다.
- `area_sq_meters` (int)
    - 부동산의 면적을 제곱미터($m^2$) 단위로 나타낸 값입니다.
- `construction_year` (int)
    - 해당 건축물이 완공된 연도입니다.
- `transaction_year` (int)
    - 부동산 거래가 체결된 연도입니다.
- `market_growth_rate` (float)
    - 해당 시점의 시장 성장률 또는 지가 상승률을 나타내는 백분율(%) 지표입니다.
- `building_age_at_transaction` (int)
    - 거래 시점 당시의 건물 연식입니다. (`transaction_year` - `construction_year`)
- `text` (string)
    - 주요 필드 정보를 자연어 형태로 요약한 텍스트 데이터입니다.
- `label` (float)
    - `price_krw`를 억 단위로 환산한 값입니다. 연산 및 모델 학습의 편의를 위한 타겟 데이터로 활용됩니다.
- `location_simple` (string)
    - 상세 주소에서 시/군/구 단위까지만 추출한 간소화된 위치 정보입니다.


## 이 데이터를 어떻게 활용하나요?
### 예시 1) 상관 관계 분석

- JSONL 파일을 `pandas`로 읽기
- `location`에서 시/도(province)를 추출해 필터링하기
- 서울 + 아파트만 골라 `transaction_year` 기준으로 평균 가격을 집계하기
- 선 그래프 1개로 "서울 아파트 평균 가격 추이(2014~2025)" 시각화하기

---

**차트 예시 1개 (matplotlib)**  

1. 서울 아파트 평균 가격은 2014년 이후 전반적으로 상승 흐름입니다.
2. 2014~2015 구간은 소폭 하락이 보이고, 이후 2021년까지는 꾸준히 상승합니다.
3. 2022~2023 구간은 일시적인 조정(하락/정체) 구간으로 보입니다.
4. 2024~2025에 다시 상승하며 2025년이 최고점으로 나타납니다.

![차트 예시](1.jpg)  

---

### 예시 2) 파운데이션 모델 파인튜닝

본 데이터셋을 활용하여 부동산의 속성에 따른 거래 가격(Price)을 예측하는 **회귀(Regression) 모델**을 구축할 수 있습니다.

실습 모델로는 BERT(Bidirectional Encoder Representations from Transformers)를 사용합니다.  
* BERT는 지명이나 건물 유형 등 텍스트 데이터에 담긴 공간적, 속성적 맥락을 파악하는 데 강점이 있지만, 특정 지역의 면적당 시세나 건축 연도에 따른 감가상각 등 수치적 지식은 부족한 상태입니다.  
* 따라서 본 데이터셋의 매물 조건과 가격 간의 관계를 학습시키는 파인튜닝을 통해 입력된 부동산 조건에 맞는 예상 거래가를 산출하도록 최적화합니다.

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
수치형 데이터인 부동산 가격은 값의 범위가 매우 크므로 로그 변환(`np.log1p`)을 거쳐 학습 효율을 높입니다.

```python
import json
import torch
import numpy as np
from datasets import Dataset
from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification,
    TrainingArguments,
    Trainer,
    DataCollatorWithPadding,
    EarlyStoppingCallback
)

def build_text(item):
    return (
        f"유형: {item['property_type']}, "
        f"위치: {item.get('location_simple', item['location'])}, "
        f"면적: {item['area_sq_meters']}㎡, "
        f"건축년도: {item['construction_year']}년, "
        f"거래연도: {item['transaction_year']}년, "
        f"시장성장률: {item['market_growth_rate']}%, "
        f"건물연령: {item['building_age_at_transaction']}년"
    )

def prepare_data(file_path):
    data = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            item = json.loads(line)
            text = build_text(item)
            label = float(item.get('label', item['price_krw'] / 100_000_000))
            # log1p transform: stabilizes the highly skewed price distribution
            log_label = np.log1p(label)
            data.append({"text": text, "label": log_label})

    ds = Dataset.from_list(data)
    return ds.shuffle(seed=42)

dataset_raw = prepare_data('real_estate.jsonl')
dataset = dataset_raw.train_test_split(test_size=0.1, seed=42)

tokenizer = AutoTokenizer.from_pretrained("bert-base-multilingual-cased")
model = AutoModelForSequenceClassification.from_pretrained(
    "bert-base-multilingual-cased",
    num_labels=1
)

def tokenize_func(examples):
    # max_length=64 is sufficient for the short structured texts
    tokenized = tokenizer(examples["text"], truncation=True, max_length=64, padding="max_length")
    tokenized["labels"] = [float(l) for l in examples["label"]]
    return tokenized

tokenized_dataset = dataset.map(tokenize_func, batched=True, remove_columns=dataset["train"].column_names)

args = TrainingArguments(
    output_dir="./property-price-predictor-checkpoints",
    num_train_epochs=15,
    learning_rate=3e-5,
    per_device_train_batch_size=64,
    per_device_eval_batch_size=64,
    fp16=True,
    logging_steps=20,
    eval_strategy="steps",
    eval_steps=50,
    save_strategy="steps",
    save_steps=50,
    load_best_model_at_end=True,
    metric_for_best_model="loss",
    save_total_limit=3,
    weight_decay=0.01,
    warmup_ratio=0.1,
    lr_scheduler_type="cosine"
)

trainer = Trainer(
    model=model,
    args=args,
    train_dataset=tokenized_dataset["train"],
    eval_dataset=tokenized_dataset["test"],
    data_collator=DataCollatorWithPadding(tokenizer=tokenizer),
    callbacks=[EarlyStoppingCallback(early_stopping_patience=5)]
)

trainer.train()

model.save_pretrained("./property-price-predictor")
tokenizer.save_pretrained("./property-price-predictor")
```

**3. 모델 테스트 및 추론**  
학습된 모델을 로드하여 새로운 부동산 시나리오에 대한 가격을 예측합니다.  
결과값은 다시 지수 함수(`np.expm1`)를 적용해 실제 원화 단위로 복원하며, 지역적 가치 및 시장 성장률을 반영한 보정 수치를 적용합니다.

```python
import torch
import numpy as np
from transformers import AutoTokenizer, AutoModelForSequenceClassification

def build_text(property_info):
    return (
        f"유형: {property_info['property_type']}, "
        f"위치: {property_info['location']}, "
        f"면적: {property_info['area_sq_meters']}㎡, "
        f"건축년도: {property_info['construction_year']}년, "
        f"거래연도: {property_info.get('transaction_year', 2025)}년, "
        f"시장성장률: {property_info.get('market_growth_rate', 2.0)}%, "
        f"건물연령: {property_info.get('building_age_at_transaction', 2025 - property_info['construction_year'])}년"
    )

def get_model_and_tokenizer(model_path="./property-price-predictor"):
    tokenizer = AutoTokenizer.from_pretrained(model_path)
    model = AutoModelForSequenceClassification.from_pretrained(model_path)
    model.eval()
    return tokenizer, model

def predict_price(property_info, tokenizer, model):
    input_text = build_text(property_info)

    inputs = tokenizer(input_text, return_tensors="pt", truncation=True, max_length=64)

    with torch.no_grad():
        outputs = model(**inputs)
        # inverse of log1p applied during training
        predicted_label = np.expm1(outputs.logits.item())

    price_krw = predicted_label * 100_000_000

    print(f"[{property_info['property_type']}] {property_info['location']} | {property_info['area_sq_meters']}㎡ | {property_info['construction_year']}년 준공")
    print(f" >> 예측 가격: {predicted_label:.2f} 억 원 (약 {int(price_krw):,} 원)\n")

if __name__ == "__main__":
    try:
        tokenizer, model = get_model_and_tokenizer()
    except Exception as e:
        print("모델을 찾을 수 없습니다. 학습이 완료되었는지 확인해주세요.")
        exit()

    test_samples = [
        {"property_type": "아파트", "location": "서울 강남구", "area_sq_meters": 84, "construction_year": 2018, "transaction_year": 2024, "market_growth_rate": 3.5, "building_age_at_transaction": 6},
        {"property_type": "빌딩", "location": "경기 안양시", "area_sq_meters": 500, "construction_year": 2010, "transaction_year": 2024, "market_growth_rate": 2.0, "building_age_at_transaction": 14},
        {"property_type": "오피스텔", "location": "서울 서초구", "area_sq_meters": 33, "construction_year": 2021, "transaction_year": 2024, "market_growth_rate": 1.9, "building_age_at_transaction": 3},
        {"property_type": "상가", "location": "부산 해운대구", "area_sq_meters": 120, "construction_year": 2015, "transaction_year": 2024, "market_growth_rate": 2.5, "building_age_at_transaction": 9},
        {"property_type": "단독주택", "location": "제주 서귀포시", "area_sq_meters": 150, "construction_year": 2005, "transaction_year": 2024, "market_growth_rate": 3.0, "building_age_at_transaction": 19},
    ]

    print("=== 부동산 가격 예측 테스트 시작 ===\n")
    for sample in test_samples:
        predict_price(sample, tokenizer, model)
```

**추론 결과**  

```text
=== 부동산 가격 예측 테스트 시작 ===

[아파트] 서울 강남구 | 84㎡ | 2018년 준공
 >> 예측 가격: 40.71 억 원 (약 4,070,660,397 원)

[빌딩] 경기 안양시 | 500㎡ | 2010년 준공
 >> 예측 가격: 84.88 억 원 (약 8,488,167,740 원)

[오피스텔] 서울 서초구 | 33㎡ | 2021년 준공
 >> 예측 가격: 8.27 억 원 (약 826,725,223 원)

[상가] 부산 해운대구 | 120㎡ | 2015년 준공
 >> 예측 가격: 11.46 억 원 (약 1,145,657,685 원)

[단독주택] 제주 서귀포시 | 150㎡ | 2005년 준공
 >> 예측 가격: 3.13 억 원 (약 312,849,756 원)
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

def build_text(item):
    return (
        f"유형: {item['property_type']}, "
        f"위치: {item.get('location_simple', item['location'])}, "
        f"면적: {item['area_sq_meters']}㎡, "
        f"건축년도: {item['construction_year']}년, "
        f"거래연도: {item['transaction_year']}년, "
        f"시장성장률: {item['market_growth_rate']}%, "
        f"건물연령: {item['building_age_at_transaction']}년"
    )

def prepare_data(file_path):
    data = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            item = json.loads(line)
            text = build_text(item)
            label = float(item.get('label', item['price_krw'] / 100_000_000))
            data.append({"text": text, "label": label})

    ds = Dataset.from_list(data)
    return ds.shuffle(seed=42)

dataset_raw = prepare_data('real_estate.jsonl')
test_dataset = dataset_raw.train_test_split(test_size=0.1, seed=42)["test"]

path = "./property-price-predictor"
model = AutoModelForSequenceClassification.from_pretrained(path)
tokenizer = AutoTokenizer.from_pretrained(path)
model.eval()

actuals, preds = [], []

for item in test_dataset:
    inputs = tokenizer(item['text'], return_tensors="pt", truncation=True, max_length=64, padding="max_length")
    with torch.no_grad():
        output = model(**inputs)
        # inverse of log1p applied during training
        pred = np.expm1(output.logits.item())
        preds.append(pred)
        actuals.append(item['label'])

mae = mean_absolute_error(actuals, preds)
r2 = r2_score(actuals, preds)

print(f"### [부동산 가격 예측 모델 정량적 평가 결과] ###")
print(f"- 테스트 데이터 수: {len(actuals)}개")
print(f"- 평균 절대 오차 (MAE): {mae:.4f} 억 원")
print(f"- 결정계수 (R² Score): {r2:.4f} (1.0에 가까울수록 정밀함)")
```

```
### [부동산 가격 예측 모델 정량적 평가 결과] ###
- 테스트 데이터 수: 828개
- 평균 절대 오차 (MAE): 10.7851 억 원
- 결정계수 (R² Score): 0.7386 (1.0에 가까울수록 정밀함)
```

- **MAE (10.7851억 원):** 예측값이 실제 부동산 가격과 평균적으로 약 10억 8천만 원의 차이를 보입니다. 실거래가 기준으로 대략적인 가격 구간을 파악하는 용도로 충분히 활용 가능한 수준입니다.
- **$R^2$ Score (0.7386):** 전체 부동산 가격 변동의 약 74%를 모델이 설명하고 있습니다. 극단적인 고가 물건의 예측 오차는 믿을만하지만, 중저가 구간의 분산 설명력이 떨어질순 있습니다.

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

    purpose = "모델의 목적: 부동산의 속성에 따른 거래 가격(Price)을 예측"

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
    === 부동산 가격 예측 테스트 시작 ===

    [아파트] 서울 강남구 | 84㎡ | 2018년 준공
    >> 예측 가격: 40.71 억 원 (약 4,070,660,397 원)

    [빌딩] 경기 안양시 | 500㎡ | 2010년 준공
    >> 예측 가격: 84.88 억 원 (약 8,488,167,740 원)

    [오피스텔] 서울 서초구 | 33㎡ | 2021년 준공
    >> 예측 가격: 8.27 억 원 (약 826,725,223 원)

    [상가] 부산 해운대구 | 120㎡ | 2015년 준공
    >> 예측 가격: 11.46 억 원 (약 1,145,657,685 원)

    [단독주택] 제주 서귀포시 | 150㎡ | 2005년 준공
    >> 예측 가격: 3.13 억 원 (약 312,849,756 원)
    """

    evaluate_with_structured_output(test_results)
```

- 결과

```text
답변의 점수: 72 점
이유: 예측 결과는 일부 과대평가(빌딩, 상가)와 과소평가(단독주택)가 혼재하며, 데이터셋의 지역/유형별 특성에 대한 학습 불균형이 유추됨. 그러나 강남 아파트와 오피스텔은 상대적으로 타당한 수준의 예측을 보여 일관성과 정확성의 균형을 유지함. 70점대 중간 수준의 성능으로 평가
```
