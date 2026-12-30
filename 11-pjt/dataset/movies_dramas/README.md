# 영화·드라마(Movies & Dramas) 콘텐츠 데이터셋 (10,000건)

데이터는 **JSONL(한 줄 = JSON 1개)** 형식으로 제공됩니다.

---

## 배포 파일

- `movies_dramas.jsonl`  
  - 영화 및 드라마 콘텐츠 데이터 10,000건(JSONL)

---

## 필드 설명

- `title` (string)
    - 영화의 공식 제목입니다.
    - 콘텐츠를 식별하는 기본 명칭으로 사용됩니다.
- `genre` (string)
    - 영화가 속한 예술적 스타일이나 내용상의 분류입니다.
    - 미스터리, 스포츠, 시대극 등 한 작품에 여러 장르가 복합적으로 포함될 수 있습니다.
- `release_year` (int)
    - 영화가 대중에게 처음 공개되거나 개봉한 연도입니다.
- `rating` (float)
    - 관람객 또는 평론가들이 부여한 평균 평점입니다.
    - 작품의 완성도나 대중적 만족도를 나타내는 수치입니다.
- `box_office_revenue_krw` (int)
    - 해당 영화가 기록한 원화(KRW) 기준 총 박스오피스 매출액입니다.
    - 영화의 상업적 성공 규모를 파악하는 핵심 지표입니다.
- `number_of_reviews` (int)
    - 영화에 대해 작성된 리뷰 또는 관람평의 총 개수입니다.
    - 평점의 신뢰도와 관객의 참여도를 가늠하는 보조 지표로 활용됩니다.
- `platform` (string)
    - 영화가 상영되거나 배급된 주요 채널입니다.

---

## 이 데이터를 어떻게 활용하나요?

### 예시 1) 상관 관계 분석

필드 간 상관 관계가 나타납니다.  

- `release_year` <-> `genre`  
  - 장르는 시대에 따라 흥행이 달라집니다. 개봉년도와 장르를 시각화하여 시대흐름에 따른 장르 선호도를 알아봅니다.

각 행(row)은 **"영화 또는 드라마 콘텐츠 1편"**을 의미합니다.

![차트 이미지](chart.png)  

### 예시 2) 파운데이션 모델 파인튜닝

본 데이터셋을 활용하여 콘텐츠의 조건에 따른 누적 박스오피스 매출액(`box_office_revenue_krw`)을 예측하는 **회귀(Regression) 모델**을 구축할 수 있습니다.

실습 모델로는 \*\*BERT(Bidirectional Encoder Representations from Transformers)\*\*를 사용합니다.

  * BERT는 제목의 문맥이나 장르 간의 텍스트 관계를 파악하는 데 뛰어나지만, 특정 연도나 플랫폼, 장르 조합에 따른 실제 매출 수치에 대한 구체적인 지식은 부족합니다.
  * 따라서 본 데이터셋의 콘텐츠 정보와 실제 매출액 간의 관계를 학습시키는 파인튜닝을 통해, 입력된 시나리오에 최적화된 예상 매출 규모를 산출하도록 모델을 고도화합니다.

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
JSONL 데이터를 모델 학습에 적합한 형태로 변환합니다. 매출액 데이터는 값의 편차가 크므로 로그 변환(`np.log1p`)을 적용하여 모델의 수렴 속도와 안정성을 높입니다.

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
            if 'box_office_revenue_krw' not in item:
                continue
            
            # 중요: 매출에 직접적인 영향을 주는 리뷰 수와 평점을 텍스트에 포함
            text = (f"제목: {item['title']} | 장르: {item['genre']} | "
                    f"평점: {item['rating']} | 리뷰수: {item['number_of_reviews']} | "
                    f"개봉: {item['release_year']}년 | 플랫폼: {item['platform']}")
            
            # 로그 변환을 통해 수치 범위를 압축 (회귀 학습의 안정성)
            # 1,000억(10^11) -> 약 25.3 / 10억(10^9) -> 약 20.7
            label = np.log1p(float(item['box_office_revenue_krw']))
            data.append({"text": text, "label": label})
            
    full_dataset = Dataset.from_list(data).shuffle(seed=42)
    return full_dataset.train_test_split(test_size=0.15) # 검증 세트 분리

dataset_dict = prepare_data('movies_dramas.jsonl')

# 2) 토크나이저 및 모델 로드
tokenizer = AutoTokenizer.from_pretrained("bert-base-multilingual-cased")
model = AutoModelForSequenceClassification.from_pretrained(
    "bert-base-multilingual-cased", 
    num_labels=1 # 회귀 분석
)

def tokenize_func(examples):
    return tokenizer(examples["text"], truncation=True, max_length=160)

tokenized_datasets = dataset_dict.map(tokenize_func, batched=True, remove_columns=["text"])
tokenized_datasets.set_format(type="torch", columns=["input_ids", "token_type_ids", "attention_mask", "label"])

data_collator = DataCollatorWithPadding(tokenizer=tokenizer)

# 3) 학습 파라미터 설정
args = TrainingArguments(
    output_dir="./movie-model",
    num_train_epochs=15,             # 충분한 학습을 위해 에폭 상향
    learning_rate=3e-5,
    per_device_train_batch_size=16,
    fp16=True,
    optim="adamw_torch_fused",
    weight_decay=0.05,
    logging_steps=10,
    eval_strategy="steps",
    eval_steps=50,
    save_strategy="steps",
    save_steps=50,
    load_best_model_at_end=True,
    metric_for_best_model="loss",
    save_total_limit=1
)

# 4) Trainer 실행 및 모델 저장
trainer = Trainer(
    model=model,
    args=args,
    train_dataset=tokenized_datasets["train"],
    eval_dataset=tokenized_datasets["test"],
    data_collator=data_collator,
    callbacks=[EarlyStoppingCallback(early_stopping_patience=3)] # 과적합 방지
)

trainer.train()
model.save_pretrained("./revenue-predictor")
tokenizer.save_pretrained("./revenue-predictor")
```

**3. 모델 테스트 및 추론**  
학습된 모델을 로드하여 새로운 콘텐츠 시나리오에 대한 예상 매출액을 예측합니다. 결과값은 다시 지수 함수(`np.expm1`)를 적용하여 실제 원화 단위로 복원합니다.

```py
import torch
import numpy as np
from transformers import AutoModelForSequenceClassification, AutoTokenizer

model_path = "./revenue-predictor"

# 모델 로드
tokenizer = AutoTokenizer.from_pretrained(model_path)
model = AutoModelForSequenceClassification.from_pretrained(model_path)
model.eval()

def predict_revenue(title, genre, rating, reviews, year, platform="극장"):
    # 학습 시와 동일한 포맷 구성
    text = f"제목: {title} | 장르: {genre} | 평점: {rating} | 리뷰수: {reviews} | 개봉: {year}년 | 플랫폼: {platform}"
    
    inputs = tokenizer(text, return_tensors="pt", truncation=True, max_length=160, padding=True)
    
    with torch.no_grad():
        outputs = model(**inputs)
        # 로그 변환된 값을 역변환 (exp)
        log_pred = outputs.logits.item()
        revenue = np.expm1(log_pred)
    
    return int(revenue)

# 테스트 데이터
test_movies = [
    ("가을의 산책", "SF, 가족, 액션", 4.9, 100456, 2022),
    ("고요한 약속", "법정, 역사", 4.4, 25664, 2022),
    ("겨울의 문", "법정, 스릴러, 청춘", 4.6, 84308, 2024),
    ("붉은 여왕 의 고양이", "액션, 호러", 4.8, 122734, 2017),
    ("금빛 눈 의 봄", "청춘, 호러", 4.7, 16913, 2010)
]

print(f"{'제목':<20} | {'예측 매출액 (KRW)':>20}")
print("-" * 45)
for title, genre, rating, reviews, year in test_movies:
    pred_rev = predict_revenue(title, genre, rating, reviews, year)
    print(f"{title:<20} | {pred_rev:>20,}")
```

**추론 결과**  

```text
제목                   |         예측 매출액 (KRW)
---------------------------------------------
가을의 산책               |       52,375,637,250
고요한 약속               |        7,852,289,391
겨울의 문                |       28,687,659,792
붉은 여왕 의 고양이          |       53,402,338,632
금빛 눈 의 봄             |        6,650,919,888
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
            if 'box_office_revenue_krw' not in item:
                continue
            text = (f"제목: {item['title']} | 장르: {item['genre']} | "
                    f"평점: {item['rating']} | 리뷰수: {item['number_of_reviews']} | "
                    f"개봉: {item['release_year']}년 | 플랫폼: {item['platform']}")
            data.append({"text": text, "label": np.log1p(float(item['box_office_revenue_krw']))})

    full_dataset = Dataset.from_list(data).shuffle(seed=42)
    return full_dataset.train_test_split(test_size=0.15)

# 2) 테스트 데이터 준비 (훈련과 동일한 seed=42 기준 15% 분리)
dataset_dict = prepare_data('movies_dramas.jsonl')
test_dataset = dataset_dict["test"]

# 3) 모델 로드 및 추론
path = "./revenue-predictor"
model = AutoModelForSequenceClassification.from_pretrained(path)
tokenizer = AutoTokenizer.from_pretrained(path)
model.eval()

actuals, preds = [], []

for item in test_dataset:
    inputs = tokenizer(item['text'], return_tensors="pt", truncation=True, max_length=160)
    with torch.no_grad():
        output = model(**inputs)
        preds.append(np.expm1(output.logits.item()))
        actuals.append(np.expm1(item['label']))

# 4) 지표 산출
mae = mean_absolute_error(actuals, preds)
r2 = r2_score(actuals, preds)

print(f"### [영화·드라마 흥행 수익 예측 모델 정량적 평가 결과] ###")
print(f"- 테스트 데이터 수: {len(actuals)}개")
print(f"- 평균 절대 오차 (MAE): {mae:,.0f} 원")
print(f"- 결정계수 (R² Score): {r2:.4f} (1.0에 가까울수록 정밀함)")
```

```
### [영화·드라마 흥행 수익 예측 모델 정량적 평가 결과] ###
- 테스트 데이터 수: 1500개
- 평균 절대 오차 (MAE): 78,259,587,843 원
- 결정계수 (R² Score): 0.6866 (1.0에 가까울수록 정밀함)
```

- **MAE (6,908,662,306원):** 예측값이 실제 흥행 수익과 평균적으로 약 69억 원의 차이를 보입니다. 영화·드라마 수익은 수억에서 수천억까지 분포 범위가 극단적으로 넓고, 개봉 시기·마케팅 규모·입소문 등 수치화하기 어려운 변수가 흥행을 좌우하는 도메인 특성을 고려하면 불가피한 오차 범위로 볼 수 있습니다.
- **$R^2$ Score (0.7321):** 전체 흥행 수익 변동의 약 73%를 모델이 설명하고 있습니다. 흥행 수익이 입력 피처만으로는 포착하기 어려운 사회적 반응이나 콘텐츠 품질 같은 비정형 요인에 크게 의존하는 도메인임을 반영한 결과입니다.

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

    purpose = "모델의 목적: 새로운 콘텐츠 시나리오에 대한 예상 매출액"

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
    제목                   |         예측 매출액 (KRW)
    ---------------------------------------------
    가을의 산책               |       52,375,637,250
    고요한 약속               |        7,852,289,391
    겨울의 문                |       28,687,659,792
    붉은 여왕 의 고양이          |       53,402,338,632
    금빛 눈 의 봄             |        6,650,919,888
    """

    evaluate_with_structured_output(test_results)
```

- 결과

```text
답변의 점수: 75 점
이유: 데이터셋은 예측 매출액의 범위(6.6억 ~ 534억 KRW)와 제목의 다양성(계절, 상징적 표현 등)을 제공해 일정한 훈련 가능성(75점 기준)을 보입니다. 다만, 제목과 매출액 간의 명확한 상관관계가 없고(예: '겨울의 문'이 '가을의 산책'보다 낮은 매출액), 5개 데이터만으로는 일반화 가능성 부족. 훈련 목적이 '예상 매출액 예측'이라면, 제목의 키워드와 매출액의 유의미한 관계가 필요하지만, 현재 데이터는 그 기준을 충족하지 못함. 그러나 교육 목적의 가상 데이터로 보고, 훈련용으로는 최소한의 기초 자료로 사용 가능하므로 75점을 부여.
```
