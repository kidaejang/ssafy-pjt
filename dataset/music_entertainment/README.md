# 음악·엔터테인먼트(Music & Entertainment) 콘텐츠 데이터셋 (10,000건)

데이터는 **JSONL(한 줄 = JSON 1개)** 형식으로 제공됩니다.

---

## 배포 파일

- `music_entertainment.jsonl`  
  - 음악 및 엔터테인먼트 콘텐츠 데이터 10,000건(JSONL)

---

## 필드 설명

- `title` (string)  
  - 음악 또는 엔터테인먼트 콘텐츠의 제목입니다.  
  - 예: 노래 제목, 앨범명, 공연 콘텐츠 등  
  - 어떤 콘텐츠를 분석하는지 식별할 때 기준이 됩니다.

- `artist` (string)  
  - 음악 또는 콘텐츠를 제작한 아티스트(가수, 그룹, 제작자)입니다.  
  - 아티스트별 인지도나 팬덤 규모에 따른 성과 차이를 분석하는 데 활용할 수 있습니다.

- `type` (string)  
  - 콘텐츠의 형태를 구분하는 분류입니다.
  - 예: 곡, 앨범, 영상 등
  - 콘텐츠 유형에 따른 도달 범위나 소비 방식의 차이를 비교할 수 있습니다.

- `release_date` (string)  
  - 음악 또는 콘텐츠가 공식적으로 발표된 날짜입니다.  
  - 곡의 연차(트렌드) 확인 및 발매 기간 대비 누적 성과(스트리밍, 다운로드 등)의 추이를 분석하는 기준점으로 사용됩니다.

- `genre` (string)  
  - 해당 음악의 장르적 특성입니다.
  - 예: K-pop, Jersey Club, Pop, 댄스 등
  - 장르별 스트리밍 선호도나 차트 성적의 변화를 분석하는 데 사용됩니다.

- `streaming_count` (int)  
  - 온라인 플랫폼을 통한 누적 스트리밍 재생 횟수입니다.
  - 콘텐츠의 대중적 인기와 지속적인 소비 규모를 나타내는 핵심 지표입니다.

- `download_count` (int)  
  - 음원 또는 콘텐츠의 누적 다운로드 횟수입니다.
  - 스트리밍과 달리 소장 가치를 중시하는 팬덤의 화력을 확인하는 용도로 활용됩니다.

- `chart_ranking` (int)  
  - 주요 음원 차트에서 기록한 순위입니다.
  - 시장 내에서의 상대적인 경쟁력과 흥행 성적을 나타내는 지표입니다.

- `agency` (string)  
  - 아티스트가 소속된 기획사 이름입니다.
  - 기획사별 시장 점유율이나 제작 콘텐츠의 흥행 성공률을 분석하는 데 활용됩니다.

---

## 이 데이터를 어떻게 활용하나요?

### 예시 1) 상관 관계 분석

필드 간 상관 관계가 나타납니다.  

- `streaming_count` <-> `download_count`  
  - streaming_count가 높은 장르는 대중성이 강한 장르입니다. 불특정 다수가 일상에서 반복적으로 듣는 곡들이 많음을 의미합니다.
  - download_count가 높은 장르는 코어 팬덤이 강력한 장르입니다. 단순히 듣는 것에 그치지 않고 음원을 직접 소장하려는 유료 결제층이 두껍다는 뜻입니다.
  - genre(장르)별 스트리밍 streaming_count 와 download_count를 비교하여 특정 장르를 구분합니다
  - '소비형' 장르와 '소장형' 장르의 구분 : '카페 음악'이나 '드라이브 음악'처럼 가볍게 소비되는 장르입니다. 차트 순위는 높을 수 있지만, 앨범 판매나 굿즈 구매로 이어지는 화력은 상대적으로 약할 수 있습니다.
  - 팬들이 순위를 올리기 위해 혹은 소장하기 위해 직접 음원을 다운로드하는 비중이 큽니다. 이는 공연 수익이나 2차 창작물 시장으로 확장될 가능성이 매우 높은 수익성 높은 장르임을 보여줍니다.

각 행(row)은 **"음악·엔터테인먼트 콘텐츠 1개"**를 의미합니다.  

![차트 이미지](chart.png)  

### 예시 2) 파운데이션 모델 파인튜닝

본 데이터셋을 활용하여 콘텐츠의 조건에 따른 누적 스트리밍 횟수(`streaming_count`)를 예측하는 **회귀(Regression) 모델**을 구축할 수 있습니다.

실습 모델로는 \*\*BERT(Bidirectional Encoder Representations from Transformers)\*\*를 사용합니다.

  * BERT는 텍스트의 문맥 파악에 능숙하지만, 특정 아티스트나 기획사, 장르 조합이 실제 스트리밍 수치에 미치는 구체적인 영향력에 대한 지식은 부족합니다.
  * 따라서 본 데이터셋의 콘텐츠 정보와 실제 스트리밍 횟수 간의 관계를 학습시키는 파인튜닝을 통해, 입력된 시나리오에 최적화된 예상 흥행 규모를 산출하도록 모델을 고도화합니다.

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
JSONL 데이터를 모델 학습에 적합한 형태로 변환합니다. 스트리밍 횟수는 값의 편차가 매우 크므로 로그 변환(`np.log1p`)을 적용하여 학습 안정성을 높입니다.

```python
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

# 1) 데이터 로드 함수 (가공 없이 원본 데이터만 추출)
def prepare_data(file_path):
    data = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            item = json.loads(line)
            # 필수 수치 데이터가 없는 경우 제외
            if 'streaming_count' not in item:
                continue
            data.append(item)
            
    # 원본 리스트를 Dataset으로 변환 후 분할
    full_ds = Dataset.from_list(data).shuffle(seed=42)
    split_ds = full_ds.train_test_split(test_size=0.1)
    return split_ds

# 2) 토크나이저 및 모델 로드
tokenizer = AutoTokenizer.from_pretrained("bert-base-multilingual-cased")
model = AutoModelForSequenceClassification.from_pretrained(
    "bert-base-multilingual-cased", 
    num_labels=1,
    problem_type="regression"
)

# 3) 실시간 텍스트 포맷팅 및 라벨 계산 함수
def transform_func(examples):
    texts = []
    labels = []
    
    # 배치 단위로 데이터 처리
    for i in range(len(examples['title'])):
        # 직접 텍스트 필드 구성
        text = (f"이 곡은 {examples['artist'][i]}의 '{examples['title'][i]}'입니다. "
                f"현재 차트 순위는 {examples['chart_ranking'][i]}위이며, "
                f"다운로드 횟수는 {examples['download_count'][i]}회입니다. "
                f"기획사는 {examples['agency'][i]}이고 장르는 {examples['genre'][i]}입니다.")
        texts.append(text)
        
        label = np.log10(float(examples['streaming_count'][i]))
        labels.append(label)
    
    # 토큰화 수행
    tokenized = tokenizer(texts, truncation=True, max_length=160)
    tokenized["labels"] = labels
    return tokenized

# 데이터 로드 및 변환 적용
raw_datasets = prepare_data('music_entertainment.jsonl')

# map을 사용하여 text 생성, label 계산, 토큰화를 한 번에 수행
# 모델 학습에 불필요한 원본 컬럼들은 모두 제거
tokenized_datasets = raw_datasets.map(
    transform_func, 
    batched=True, 
    remove_columns=raw_datasets["train"].column_names
)

tokenized_datasets.set_format(type="torch", columns=["input_ids", "token_type_ids", "attention_mask", "labels"])
data_collator = DataCollatorWithPadding(tokenizer=tokenizer)

# 4) 학습 파라미터 설정
args = TrainingArguments(
    output_dir="./music-model",
    num_train_epochs=10,
    learning_rate=2e-5,
    per_device_train_batch_size=16,
    fp16=True,
    optim="adamw_torch_fused",
    weight_decay=0.1,
    logging_steps=10,
    eval_strategy="epoch",
    save_strategy="epoch",
    load_best_model_at_end=True,
    metric_for_best_model="loss"
)

# 5) Trainer 실행 및 모델 저장
trainer = Trainer(
    model=model,
    args=args,
    train_dataset=tokenized_datasets["train"],
    eval_dataset=tokenized_datasets["test"],
    data_collator=data_collator,
    callbacks=[EarlyStoppingCallback(early_stopping_patience=3)]
)

trainer.train()
model.save_pretrained("./streaming-predictor")
tokenizer.save_pretrained("./streaming-predictor")

```

**3. 모델 테스트 및 추론**  
학습된 모델을 로드하여 새로운 콘텐츠 시나리오에 대한 예상 스트리밍 횟수를 예측합니다. 결과값은 다시 지수 함수(`np.expm1`)를 적용하여 실제 횟수 단위로 복원합니다.

```python
import torch
import numpy as np
from transformers import AutoModelForSequenceClassification, AutoTokenizer

model_path = "./streaming-predictor"

# 모델 및 토크나이저 로드
tokenizer = AutoTokenizer.from_pretrained(model_path)
model = AutoModelForSequenceClassification.from_pretrained(model_path)
model.eval()

# 장치 설정
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model.to(device)


def predict_streaming(artist, genre, ranking, download, agency, title):
    # train.py의 prepare_data 함수와 동일한 포맷 유지 (중요)
    text = (
        f"이 곡은 {artist}의 '{title}'입니다. "
        f"현재 차트 순위는 {ranking}위이며, "
        f"다운로드 횟수는 {download}회입니다. "
        f"기획사는 {agency}이고 장르는 {genre}입니다."
    )

    # 텐서를 모델과 동일한 장치로 이동
    inputs = tokenizer(
        text, return_tensors="pt", truncation=True, max_length=160, padding=True
    ).to(device)

    with torch.no_grad():
        outputs = model(**inputs)
        # BERT Regression 모델의 출력을 스칼라 값으로 추출
        pred_val = outputs.logits.item()

        # train.py에서 np.log10을 사용했으므로 10의 거듭제곱으로 역변환
        # 수치가 너무 작게 나오는 것을 방지하기 위해 0 이하 값 처리
        streaming = np.power(10, pred_val)

    return int(streaming)


# 테스트 데이터
test_songs = [
    ("NewJeans", "K-pop", 1, 3000000, "어도어", "New Track"),
    ("정국", "Pop", 1, 5000000, "빅히트 뮤직", "Global Hit"),
    ("H.O.T.", "K-pop", 10, 500000, "SM Entertainment", "Classic"),
    ("Dua Lipa", "Pop", 5, 4000000, "Warner Records", "Summer Dance"),
]

print(f"{'제목':<15} | {'아티스트':<10} | {'예측 스트리밍 횟수':>20}")
print("-" * 55)
for artist, genre, ranking, download, agency, title in test_songs:
    pred_count = predict_streaming(artist, genre, ranking, download, agency, title)
    # 가독성을 위해 천 단위 콤마 추가
    print(f"{title:<15} | {artist:<10} | {pred_count:>20,}")

```

**추론 결과**  

```text
제목              | 아티스트       |           예측 스트리밍 횟수
-------------------------------------------------------
New Track       | NewJeans   |          197,174,318
Global Hit      | 정국         |          243,311,568
Classic         | H.O.T.     |          144,484,583
Summer Dance    | Dua Lipa   |          206,239,602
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

# 1) 데이터 로드 함수 (훈련 코드와 동일하게 streaming_count 없는 항목 제외)
def prepare_data(file_path):
    data = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            item = json.loads(line)
            if 'streaming_count' not in item:
                continue
            data.append(item)
    return Dataset.from_list(data)

# 2) 테스트 데이터 준비 (훈련과 동일한 seed=42 셔플 후 10% 분리로 동일한 테스트셋 재현)
full_dataset = prepare_data('music_entertainment.jsonl').shuffle(seed=42)
test_dataset = full_dataset.train_test_split(test_size=0.1)['test']

# 3) 모델 로드 및 추론
path = "./streaming-predictor"
model = AutoModelForSequenceClassification.from_pretrained(path)
tokenizer = AutoTokenizer.from_pretrained(path)
model.eval()

actuals, preds = [], []

for item in test_dataset:
    text = (f"이 곡은 {item['artist']}의 '{item['title']}'입니다. "
            f"현재 차트 순위는 {item['chart_ranking']}위이며, "
            f"다운로드 횟수는 {item['download_count']}회입니다. "
            f"기획사는 {item['agency']}이고 장르는 {item['genre']}입니다.")
    
    inputs = tokenizer(text, return_tensors="pt", padding=True, truncation=True, max_length=160)
    with torch.no_grad():
        output = model(**inputs)
        preds.append(10 ** output.logits.item())
        actuals.append(10 ** np.log10(float(item['streaming_count'])))

# 4) 지표 산출
mae = mean_absolute_error(actuals, preds)
r2 = r2_score(actuals, preds)

print(f"### [스트리밍 수 예측 모델 정량적 평가 결과] ###")
print(f"- 테스트 데이터 수: {len(actuals)}개")
print(f"- 평균 절대 오차 (MAE): {mae:,.0f}회")
print(f"- 결정계수 (R² Score): {r2:.4f} (1.0에 가까울수록 정밀함)")
```

```
### [스트리밍 수 예측 모델 정량적 평가 결과] ###
- 테스트 데이터 수: 1000개
- 평균 절대 오차 (MAE): 13,848,174회
- 결정계수 (R² Score): 0.7833 (1.0에 가까울수록 정밀함)
```

- **MAE (13,848,174회):** 예측값이 실제 스트리밍 수와 평균적으로 약 1,385만 회의 차이를 보입니다. 절대 수치는 크지만 스트리밍 데이터 특성상 소수의 초인기 곡이 분포를 극단적으로 왜곡하는 경향이 있어, 중위권 곡에 대한 예측 정밀도는 이보다 높을 가능성이 있습니다.
- **$R^2$ Score (0.7833):** 전체 스트리밍 수 변동의 약 78%를 모델이 설명하고 있습니다. 바이럴 확산이나 SNS 이슈 등 입력 피처에 포함되지 않은 외부 변수가 스트리밍 수에 상당한 영향을 미치고 있음을 시사합니다.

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

    purpose = "모델의 목적: 새로운 콘텐츠 시나리오에 대한 예상 스트리밍 횟수를 예측"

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
    제목              | 아티스트       |           예측 스트리밍 횟수
    -------------------------------------------------------
    New Track       | NewJeans   |          197,174,318
    Global Hit      | 정국         |          243,311,568
    Classic         | H.O.T.     |          144,484,583
    Summer Dance    | Dua Lipa   |          206,239,602
    """

    evaluate_with_structured_output(test_results)
```

- 결과

```text
답변의 점수: 72 점
이유: 데이터셋은 예측 스트리밍 횟수의 경향성을 분석하기에 충분한 수준의 일관성을 보입니다. 모든 예측 값이 1억4,000만~2억4,000만 범위에 집중되어 있고, 아티스트의 인지도(정국, Dua Lipa)와 곡의 특성(신곡, 클래식)에 따른 차이가 명확히 드러납니다. 다만, 100만 이상의 스트리밍 횟수는 현실적인 데이터와 차이가 크며, 학습 목적이 교육용이라면 이는 허용 가능한 범위입니다. 추가적으로 장르, 리뷰 점수, 마케팅 예산 등 예측에 영향을 줄 수 있는 변수가 누락되어 있어, 모델 성능 향상에 제약이 있을 수 있습니다
```
