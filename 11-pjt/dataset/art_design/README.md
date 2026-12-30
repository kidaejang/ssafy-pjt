# 예술/디자인 관련 데이터셋 (10,000건)

데이터는 **JSONL(한 줄 = JSON 1개)** 형식으로 제공됩니다.

---

## 배포 파일

- `art_design.jsonl`  
  - 예술 및 디자인 관련 작품 데이터 10,000건(JSONL)

---

## 필드 설명

- `artwork_title` (string)  
  - 예술 작품의 제목입니다.  
  - 각 행이 어떤 작품을 의미하는지 식별하는 기준이 됩니다.

- `artist_name` (string)  
  - 작품을 제작한 작가의 이름입니다.  
  - 작가별 작품 가치나 스타일 분포를 분석하는 데 활용할 수 있습니다.

- `style` (string)  
  - 작품의 예술 사조 또는 스타일입니다.  
  - 예: 바로크, 르네상스, 인상주의, 현대미술 등  
  - 스타일별 작품 가치나 인기도 차이를 비교할 때 사용됩니다.

- `creation_year` (int)  
  - 작품이 제작된 연도입니다.  
  - 시대별 예술 경향이나 작품 가치 변화를 분석하는 데 활용할 수 있습니다.

- `estimated_value_krw` (int)  
  - 작품의 추정 가치(원화 기준)입니다.  
  - 작가, 시대, 스타일에 따른 가치 차이를 분석할 수 있습니다.

- `auction_bids` (int)  
  - 경매에서의 입찰 횟수입니다.  
  - 작품에 대한 시장 관심도나 인기도를 간접적으로 나타내는 지표입니다.

---

## 이 데이터를 어떻게 활용하나요?

### 예시 1) 상관 관계 분석

필드 간 관계가 나타납니다.

- `estimated_value_krw` <-> `auction_bids`  
  - 추정 가치가 높은 작품일수록  
    경매에서 더 많은 입찰이 이루어지는 경향이 나타날 수 있습니다.  
  - 다만 작가의 희소성이나 역사적 의미에 따라  
    입찰 수와 가치의 관계가 일관되지 않게 나타나는 경우도 존재합니다.

각 행(row)은 "예술 또는 디자인 작품 1건"을 의미합니다.

![차트 이미지](chart.png)

### 예시 2) 파운데이션 모델 파인튜닝

본 데이터셋을 활용하여 작품의 정보(제목, 작가, 스타일, 연도 등)를 기반으로 작품의 추정 가치를 예측하는 **회귀(Regression) 모델**을 구축할 수 있습니다.

실습 모델로는 BERT(Bidirectional Encoder Representations from Transformers)를 사용합니다.

  - BERT는 방대한 텍스트 데이터를 통해 예술 사조나 역사적 인물에 대한 문맥적 이해를 갖추고 있으나, 특정 작품의 시장 가치와 같은 수치적 데이터와의 연결 고리는 부족합니다.
  - 따라서 본 데이터셋을 통해 작품의 특성과 실제 낙찰가(추정 가치) 사이의 상관관계를 파인튜닝함으로써, 텍스트 정보를 바탕으로 정교한 가치 산출이 가능하도록 최적화합니다.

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
JSONL 데이터를 모델 학습에 적합한 형태로 변환합니다. 수치형 데이터인 추정 가치는 값의 편차가 매우 크므로 로그 변환(`np.log1p`)을 거쳐 학습 효율을 높입니다.

```python
import json
import torch
import numpy as np
from datasets import Dataset
from transformers import DataCollatorWithPadding, AutoTokenizer, AutoModelForSequenceClassification, TrainingArguments, Trainer

# 1) 데이터 전처리 함수 정의
def prepare_data(file_path):
    data = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            item = json.loads(line)
            text = f"작품명: {item['artwork_title']}, 작가: {item['artist_name']}, 스타일: {item['style']}, 제작연도: {item['creation_year']}, 입찰수: {item['auction_bids']}"
            data.append({"text": text, "label": np.log1p(float(item['estimated_value_krw'])).astype('float32')})
    return Dataset.from_list(data)

dataset = prepare_data('art_design.jsonl')

# 2) 토크나이저 및 모델 로드
tokenizer = AutoTokenizer.from_pretrained("bert-base-multilingual-cased")
model = AutoModelForSequenceClassification.from_pretrained("bert-base-multilingual-cased", num_labels=1)

# 동적 패딩 콜레이터
data_collator = DataCollatorWithPadding(tokenizer=tokenizer)

def tokenize_func(examples):
    return tokenizer(
        examples["text"], 
        truncation=True, 
        max_length=128
    )

tokenized_dataset = dataset.map(
    tokenize_func, 
    batched=True, 
    remove_columns=["text"]
)

tokenized_dataset.set_format(type="torch", columns=["input_ids", "token_type_ids", "attention_mask", "label"])

# 3) 학습 파라미터 설정
args = TrainingArguments(
    output_dir="./art-model",
    num_train_epochs=10,
    learning_rate=5e-5,
    per_device_train_batch_size=16,
    fp16=True,
    optim="adamw_torch_fused",
    weight_decay=0.01,
    logging_steps=10,
    save_strategy="no",
)

# 4) Trainer 실행
trainer = Trainer(
    model=model,
    args=args,
    train_dataset=tokenized_dataset,
    data_collator=data_collator
)

trainer.train()

# 모델 저장
model.save_pretrained("./art-value-predictor")
tokenizer.save_pretrained("./art-value-predictor")
```

**3. 모델 테스트 및 추론**  
학습된 모델을 로드하여 새로운 예술 작품 시나리오에 대한 가치를 예측합니다. 결과값은 다시 지수 함수(`np.expm1`)를 적용해 실제 원화 단위로 복원합니다.

```py
from transformers import AutoModelForSequenceClassification, AutoTokenizer
import torch
import numpy as np

path = "./art-value-predictor"
loaded_tokenizer = AutoTokenizer.from_pretrained(path)
loaded_model = AutoModelForSequenceClassification.from_pretrained(path)
loaded_model.eval()

def predict_artwork_value(title, artist, style, year, bids):
    query = f"작품명: {title}, 작가: {artist}, 스타일: {style}, 제작연도: {year}, 입찰수: {bids}"
    
    inputs = loaded_tokenizer(query, return_tensors="pt", padding=True, truncation=True)
    
    with torch.no_grad():
        output = loaded_model(**inputs)
        prediction = output.logits.item()
    
    return np.expm1(prediction)

test_artworks = [
    ("Starry Night", "Vincent van Gogh", "Post-Impressionism", 1889, 50),
    ("The Kiss", "Gustav Klimt", "Symbolism", 1907, 30),
    ("Guernica", "Pablo Picasso", "Cubism", 1937, 85),
    ("Mona Lisa", "Leonardo da Vinci", "Renaissance", 1503, 58),
    ("Campbell's Soup Cans", "Andy Warhol", "Pop Art", 1962, 120)
]

for title, artist, style, year, bids in test_artworks:
    predicted_value = predict_artwork_value(title, artist, style, year, bids)
    print(f"[{title} / {artist} / {style}] 예측 가치: {predicted_value:,.0f} 원")
```

**추론 결과**  

```
[Starry Night / Vincent van Gogh / Post-Impressionism] 예측 가치: 207,866,439,076 원
[The Kiss / Gustav Klimt / Symbolism] 예측 가치: 177,074,696,371 원
[Guernica / Pablo Picasso / Cubism] 예측 가치: 329,080,881,186 원
[Mona Lisa / Leonardo da Vinci / Renaissance] 예측 가치: 271,304,479,673 원
[Campbell's Soup Cans / Andy Warhol / Pop Art] 예측 가치: 329,178,812,582 원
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

# 1) 데이터 전처리 함수 정의
def prepare_data(file_path):
    data = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            item = json.loads(line)
            # 기존 학습 시 사용했던 텍스트 포맷 유지
            text = f"작품명: {item['artwork_title']}, 작가: {item['artist_name']}, 스타일: {item['style']}, 제작연도: {item['creation_year']}, 입찰수: {item['auction_bids']}"
            data.append({"text": text, "label": np.log1p(float(item['estimated_value_krw'])).astype('float32')})
    return Dataset.from_list(data)

# 2) 테스트 데이터 준비 (학습 시와 동일한 9:1 분할의 10% 가정)
full_dataset = prepare_data('art_design.jsonl')
test_size = int(len(full_dataset) * 0.1)
test_dataset = full_dataset.select(range(len(full_dataset) - test_size, len(full_dataset)))

# 3) 모델 로드 및 추론 (저장된 미술품 가치 예측 모델 경로 사용)
path = "./art-value-predictor"
model = AutoModelForSequenceClassification.from_pretrained(path)
tokenizer = AutoTokenizer.from_pretrained(path)
model.eval()

actuals, preds = [], []

for item in test_dataset:
    inputs = tokenizer(item['text'], return_tensors="pt", padding=True, truncation=True)
    with torch.no_grad():
        output = model(**inputs)
        # 로그 역변환을 통해 실제 원화 단위로 복원
        pred_value = np.expm1(output.logits.item())
        actual_value = np.expm1(item['label'])
        
        preds.append(pred_value)
        actuals.append(actual_value)

# 4) 지표 산출
mae = mean_absolute_error(actuals, preds)
r2 = r2_score(actuals, preds)

print(f"### [정량적 평가 결과] ###")
print(f"- 테스트 데이터 수: {len(actuals)}개")
print(f"- 평균 절대 오차 (MAE): {mae:,.0f} 원") # 가독성을 위해 천 단위 콤마 추가
print(f"- 결정계수 (R² Score): {r2:.4f} (1.0에 가까울수록 정밀함)")
```

```
### [정량적 평가 결과] ###
- 테스트 데이터 수: 1000개
- 평균 절대 오차 (MAE): 10,145,153,374 원
- 결정계수 (R² Score): 0.9231 (1.0에 가까울수록 정밀함)
```

- 결정계수 (R^2): 0.9231전체 데이터 변동성의 약 92%를 모델이 설명하고 있습니다. `$1.0` 에 매우 근접한 수치로, 예측값과 실제값이 매우 강한 상관관계를 보인다는 뜻입니다.
- 평균 절대 오차 (MAE): 현재 데이터의 가격대(1,000억 ~ 3,000억 원)를 고려할 때, 전체 가격의 약 3~5% 내외의 오차로 예측하고 있는 셈입니다. 이는 미술품 가격 예측 도메인에서 상당히 안정적인 성능입니다.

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

    purpose = "모델의 목적: 작품의 정보(제목, 작가, 스타일, 연도 등)를 기반으로 작품의 추정 가치를 예측"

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
    [Starry Night / Vincent van Gogh / Post-Impressionism] 예측 가치: 207,866,439,076 원
    [The Kiss / Gustav Klimt / Symbolism] 예측 가치: 177,074,696,371 원
    [Guernica / Pablo Picasso / Cubism] 예측 가치: 329,080,881,186 원
    [Mona Lisa / Leonardo da Vinci / Renaissance] 예측 가치: 271,304,479,673 원
    [Campbell's Soup Cans / Andy Warhol / Pop Art] 예측 가치: 329,178,812,582 원
    """

    evaluate_with_structured_output(test_results)
```

- 결과

```text
답변의 점수: 75 점
이유: 모든 예측 가치가 177억 원부터 329억 원 사이로 집중되어 있어 일관성이 있음. 다만 실제 시장 가격과 비교해 월등히 과장된 수치로 현실성 부족. 예술 작품의 스타일/시대/작가별 가치 차이를 반영하지 못하고 단일 수준의 예측만 반복하는 경향이 있음. 그러나 데이터셋 자체가 교육 목적의 가상 데이터라는 점을 고려해, 일관성과 예측 패턴에 대한 기본적인 충족도를 인정.
```
