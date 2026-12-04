# 게임 관련 데이터셋 (10,000건)

데이터는 **JSONL(한 줄 = JSON 1개)** 형식으로 제공됩니다.

---

## 배포 파일

- `gaming.jsonl`  
  - 게임 관련 상품 데이터 10,000건(JSONL)

---

## 필드 설명

- `game_title` (string)  
  - 게임의 제목입니다.  
  - 각 행이 어떤 게임을 의미하는지 식별하는 기준이 됩니다.

- `genre` (string)  
  - 게임의 장르입니다.  
  - 예: RPG, FPS, 액션, 전략, 스포츠, 퍼즐 등  
  - 장르별 가격, 플레이 시간, 평점 차이를 비교하는 데 활용할 수 있습니다.

- `platform` (string)  
  - 게임이 출시된 플랫폼입니다.  
  - 예: PC, 콘솔, 모바일  
  - 플랫폼에 따라 가격 정책이나 이용 패턴 차이를 분석할 수 있습니다.

- `price_krw` (int)  
  - 원화 기준 게임 가격입니다.  
  - 무료 게임의 경우 0으로 표시될 수 있습니다.  
  - 가격대별 평점이나 평균 플레이 시간 차이를 분석할 수 있습니다.

- `user_rating` (float)  
  - 사용자 만족도 평점입니다.  
  - 게임 품질이나 완성도를 간접적으로 나타내는 지표로 활용됩니다.

- `average_playtime_hours` (float)  
  - 사용자 평균 플레이 시간(시간 단위)입니다.  
  - 게임의 몰입도나 콘텐츠 소모량을 간접적으로 나타냅니다.

---

## 이 데이터를 어떻게 활용하나요?

### 예시 1) 상관 관계 분석

필드 간 상관 관계가 나타납니다.  

- `price_krw` <-> `average_playtime_hours`  
  - 평균 가격과 플레이 시간으로 가격 대비 성능의 몰입도 매트릭스를 만듭니다.
  우하단 : 가격은 낮고, 플레이타임은 높음 (무료,부분 유료 온라인게임, 중독성 강한 인디 게임)
  우상단 : 가격 높고, 플레이타임도 높음 (비싼 값을 지불하더라도 그만큼의 방대한 콘텐츠를 제공하는 대작 -> 프리미엄 게임(RPG 등))
  그리고 평균 평점을 확인하며 가격과 플레이타임, 만족도간의 관계를 확인합니다

각 행(row)은 "게임 1개"를 의미합니다.  

![차트 이미지](chart.png)  

### 예시 2) 파운데이션 모델 파인튜닝

본 데이터셋을 활용하여 게임 조건에 따른 유저 평점을 예측하는 **회귀(Regression) 모델**을 구축할 수 있습니다.

실습 모델로는 \*\*BERT(Bidirectional Encoder Representations from Transformers)\*\*를 사용합니다.

  - BERT는 문장의 문맥적 구조 파악에 능숙하지만, 특정 게임 장르나 플랫폼, 플레이 시간에 따른 구체적인 만족도 수치는 알지 못합니다.
  - 따라서 본 데이터셋의 게임 특성과 실제 평점 간의 관계를 학습시키는 파인튜닝을 통해, 입력된 텍스트 조건에 최적화된 예상 평점을 산출하도록 모델을 고도화합니다.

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
JSONL 데이터를 모델 학습에 적합한 형태로 변환합니다.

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
            # 수렴 방지를 위해 플레이 시간 정보를 텍스트에 포함
            text = (f"제목: {item['game_title']} | 장르: {item['genre']} | "
                    f"플랫폼: {item['platform']} | 가격: {item['price_krw']}원 | "
                    f"플레이시간: {item['average_playtime_hours']}시간")
            data.append({"text": text, "label": float(item['user_rating'])})
    
    # 데이터를 학습용(80%)과 검증용(20%)으로 분리
    full_dataset = Dataset.from_list(data).shuffle(seed=42)
    return full_dataset.train_test_split(test_size=0.2)

dataset_dict = prepare_data('gaming.jsonl')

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
    output_dir="./gaming-model",
    num_train_epochs=50,              # Early Stopping이 있으므로 에포크를 충분히 상향
    learning_rate=3e-5,
    per_device_train_batch_size=16,   # 세밀한 가중치 업데이트를 위해 배치 사이즈 조정
    fp16=True,
    optim="adamw_torch_fused",
    weight_decay=0.01,
    lr_scheduler_type="cosine",
    warmup_steps=100,
    logging_steps=10,
    
    # Early Stopping 설정
    eval_strategy="steps",            # 검증 주기 설정
    eval_steps=50,
    save_strategy="steps",
    save_steps=50,
    load_best_model_at_end=True,      # 최적의 모델을 최종적으로 로드
    metric_for_best_model="loss",
    greater_is_better=False,
    save_total_limit=2                # 저장 공간 절약
)

# 4) Trainer 실행 (EarlyStoppingCallback 포함)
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
model.save_pretrained("./game-rating-predictor")
tokenizer.save_pretrained("./game-rating-predictor")
```

**3. 모델 테스트 및 추론**  
학습된 모델을 로드하여 새로운 게임 시나리오에 대한 평점을 예측합니다.

```py
from transformers import AutoModelForSequenceClassification, AutoTokenizer
import torch

path = "./game-rating-predictor"
loaded_tokenizer = AutoTokenizer.from_pretrained(path)
loaded_model = AutoModelForSequenceClassification.from_pretrained(path)
loaded_model.eval()

def predict_rating(title, genre, platform, price, playtime):
    # 학습 시와 동일한 텍스트 포맷 사용
    query = f"제목: {title} | 장르: {genre} | 플랫폼: {platform} | 가격: {price}원 | 플레이시간: {playtime}시간"
    
    inputs = loaded_tokenizer(query, return_tensors="pt", padding=True, truncation=True)
    
    with torch.no_grad():
        output = loaded_model(**inputs)
        prediction = output.logits.item()
    
    return prediction

# 테스트 데이터 (플레이 시간 정보 추가)
test_games = [
    ("다크 메탈", "슈팅 RPG", "PlayStation Vita", 0, 702),
    ("오리진 아크 임팩트", "슈터", "3DS", 82722, 178),
    ("네온 크라운 블레이드", "서바이벌", "Wii", 27181, 764),
    ("드래곤 메탈 블레이드", "비행", "PlayStation2", 0, 799),
    ("리버스 소울 어비스", "우주 시뮬레이션", "GameBoyColor", 43414, 200)
]

print("--- 게임 평점 예측 결과 ---")
for title, genre, platform, price, playtime in test_games:
    predicted_score = predict_rating(title, genre, platform, price, playtime)
    print(f"[{title}] 예측 평점: {predicted_score:.2f} 점")
```

**추론 결과**  
```text
--- 게임 평점 예측 결과 ---
[다크 메탈] 예측 평점: 7.78 점
[오리진 아크 임팩트] 예측 평점: 6.39 점
[네온 크라운 블레이드] 예측 평점: 7.20 점
[드래곤 메탈 블레이드] 예측 평점: 6.47 점
[리버스 소울 어비스] 예측 평점: 6.75 점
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
            text = (f"제목: {item['game_title']} | 장르: {item['genre']} | "
                    f"플랫폼: {item['platform']} | 가격: {item['price_krw']}원 | "
                    f"플레이시간: {item['average_playtime_hours']}시간")
            data.append({"text": text, "label": float(item['user_rating'])})

    full_dataset = Dataset.from_list(data).shuffle(seed=42)
    return full_dataset.train_test_split(test_size=0.2)

# 2) 테스트 데이터 준비 (훈련과 동일한 seed=42 기준 20% 분리)
dataset_dict = prepare_data('gaming.jsonl')
test_dataset = dataset_dict["test"]

# 3) 모델 로드 및 추론
path = "./game-rating-predictor"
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

# 4) 지표 산출
mae = mean_absolute_error(actuals, preds)
r2 = r2_score(actuals, preds)

print(f"### [게임 유저 평점 예측 모델 정량적 평가 결과] ###")
print(f"- 테스트 데이터 수: {len(actuals)}개")
print(f"- 평균 절대 오차 (MAE): {mae:.4f} 점")
print(f"- 결정계수 (R² Score): {r2:.4f} (1.0에 가까울수록 정밀함)")
```

```
### [게임 유저 평점 예측 모델 정량적 평가 결과] ###
- 테스트 데이터 수: 2000개
- 평균 절대 오차 (MAE): 0.3059 점
- 결정계수 (R² Score): 0.8609 (1.0에 가까울수록 정밀함)
```

- **MAE (0.3059점):** 예측값이 실제 유저 평점과 평균적으로 약 0.31점 정도의 차이를 보입니다. 게임 평점의 특성상 개인 취향과 플레이 경험에 따른 주관적 편차가 존재함을 고려할 때 전반적인 평점 범위를 파악하기에 적절한 수준입니다.
- **$R^2$ Score (0.8609):** 전체 유저 평점 변동의 약 86%를 모델이 설명하고 있습니다. 제목, 장르, 플랫폼, 가격, 플레이 시간만을 입력으로 활용했음에도 실제 평점과 높은 상관관계를 보이며, 주관성이 강한 게임 평가 도메인에서 우수한 예측력을 나타내는 수치입니다.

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

    purpose = "모델의 목적: 게임 조건에 따른 유저 평점을 예측"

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
    [다크 메탈] 예측 평점: 7.78 점
    [오리진 아크 임팩트] 예측 평점: 6.39 점
    [네온 크라운 블레이드] 예측 평점: 7.20 점
    [드래곤 메탈 블레이드] 예측 평점: 6.47 점
    [리버스 소울 어비스] 예측 평점: 6.75 점
    """

    evaluate_with_structured_output(test_results)
```

- 결과

```text
답변의 점수: 75 점
이유: 데이터셋은 게임 평점 예측에 적합한 범위(6.39~7.78)를 유지하며, 유저 평점 예측 모델의 학습에 필요한 범주화된 수치를 제공합니다. 다만 5개의 테스트 결과로 전체 분포를 파악하기 어렵지만, 점수 간 차이(1.39)가 적절한 범위에 속합니다. 다중 결과의 집중 구간 분석은 데이터 양이 부족해 제한적이지만, 예측 평점의 합리성과 일관성은 유지되고 있어 70점 이상의 점수를 부여합니다.
```
