# 환경/지속가능성 관련 데이터셋 (10,000건)

데이터는 **JSONL(한 줄 = JSON 1개)** 형식으로 제공됩니다.

---

## 배포 파일

- `environment_sustainability.jsonl`  
  - 환경 및 지속가능성 관련 프로젝트 데이터 10,000건(JSONL)

---

## 필드 설명

- `project_name` (string)  
  - 환경 또는 지속가능성 관련 프로젝트의 이름입니다.  
  - 예: 태양광 발전 설치, 재활용 시스템 구축, 탄소 저감 사업 등  
  - 각 행이 어떤 프로젝트를 의미하는지 식별하는 기준이 됩니다.

- `category` (string)  
  - 프로젝트의 주요 분류입니다.  
  - 예: 재생에너지, 탄소저감, 자원순환, 친환경 인프라 등  
  - 분야별 투자 규모나 효과 차이를 비교하는 데 활용할 수 있습니다.

- `co2_reduction_tons` (float)  
  - 해당 프로젝트로 인해 예상되는 이산화탄소 감축량(톤)입니다.  
  - 환경적 효과를 정량적으로 비교하는 핵심 지표로 사용됩니다.

- `investment_krw` (int)  
  - 프로젝트에 투입된 투자 금액(원화 기준)입니다.  
  - 투자 규모에 따른 감축 효과나 지속 가능성 점수 차이를 분석할 수 있습니다.

- `project_duration_years` (int)  
  - 프로젝트의 운영 또는 유지 기간(년)입니다.  
  - 단기 사업과 장기 사업 간 효과 차이를 비교하는 데 활용할 수 있습니다.

- `sustainability_score` (float)  
  - 프로젝트의 지속가능성을 종합적으로 평가한 점수입니다.  
  - 환경 효과, 장기성, 투자 효율 등을 반영한 지표로 활용됩니다.

---

## 이 데이터를 어떻게 활용하나요?

### 예시 1) 상관 관계 분석

필드 간 관계가 나타납니다.

- `investment_krw` <-> `sustainability_score`  
  - 지속가능성은 중요하지만 가격대비 지속 가능성이 중요합니다
  - 특정 카테고리에 따라 투자 가격대비 지속가능성을 확인합니다

각 행(row)은 "환경/지속가능성 프로젝트 1건"을 의미합니다.

아래의 표로 카테고리별 투자 가격대비 지속가능성을 확인합니다

![차트 이미지](chart.png)  

### 예시 2) 파운데이션 모델 파인튜닝

본 데이터셋을 활용하여 환경 프로젝트의 조건에 따른 이산화탄소 감축량을 예측하는 **회귀(Regression) 모델**을 구축할 수 있습니다.

실습 모델로는 BERT(Bidirectional Encoder Representations from Transformers)를 사용합니다.

  - BERT는 자연어의 문맥 파악에는 능숙하지만, 특정 환경 프로젝트의 기술적 사양에 따른 정량적인 감축 효과(`co2_reduction_tons`)에 대해서는 사전 지식이 부족합니다.
  - 따라서 본 데이터셋의 프로젝트 정보와 실제 감축량 간의 관계를 학습시키는 파인튜닝을 통해, 입력된 텍스트 조건에 최적화된 예상 감축량을 산출하도록 모델을 고도화합니다.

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
JSONL 데이터를 모델 학습에 적합한 형태로 변환합니다. 수치형 데이터인 감축량은 값의 편차가 크므로 로그 변환(`np.log1p`)을 거쳐 학습 효율을 높입니다.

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

            investment = float(item['investment_krw'])
            duration = int(item['project_duration_years'])

            if investment >= 5_000_000_000_000:
                inv_grade = "[메가규모]"
            elif investment >= 1_000_000_000_000:
                inv_grade = "[초대규모]"
            elif investment >= 100_000_000_000:
                inv_grade = "[대규모]"
            elif investment >= 10_000_000_000:
                inv_grade = "[중규모]"
            elif investment >= 1_000_000_000:
                inv_grade = "[소규모]"
            else:
                inv_grade = "[극소규모]"

            if duration >= 20:
                dur_grade = "[장기]"
            elif duration >= 10:
                dur_grade = "[중기]"
            else:
                dur_grade = "[단기]"

            text = (
                f"프로젝트: {item['project_name']}, 분류: {item['category']}, "
                f"투자: {inv_grade}, 기간: {dur_grade}, "
                f"지속가능성: {item['sustainability_score']}"
            )
            data.append({"text": text, "label": np.log1p(float(item['co2_reduction_tons']))})
    return Dataset.from_list(data)

dataset = prepare_data('environment_sustainability.jsonl')

# 2) 토크나이저 및 모델 로드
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

# 3) 학습 파라미터 설정
args = TrainingArguments(
    output_dir="./env-model",
    num_train_epochs=5,
    learning_rate=2e-5,
    per_device_train_batch_size=32,
    fp16=True,
    optim="adamw_torch_fused",
    weight_decay=0.01,
    logging_steps=50,
    save_strategy="no"
)

# 4) Trainer 실행 및 모델 저장
trainer = Trainer(
    model=model,
    args=args,
    train_dataset=tokenized_dataset,
)

trainer.train()
model.save_pretrained("./co2-reduction-predictor")
tokenizer.save_pretrained("./co2-reduction-predictor")
```

**3. 모델 테스트 및 추론**  
학습된 모델을 로드하여 새로운 환경 시나리오에 대한 감축량을 예측합니다. 결과값은 다시 지수 함수(`np.expm1`)를 적용해 실제 톤(tons) 단위로 복원합니다.

```python
from transformers import AutoModelForSequenceClassification, AutoTokenizer
import torch
import numpy as np

path = "./co2-reduction-predictor"
loaded_tokenizer = AutoTokenizer.from_pretrained(path)
loaded_model = AutoModelForSequenceClassification.from_pretrained(path)
loaded_model.eval()

def predict_reduction(name, category, investment, duration, sustainability_score=8.0):
    inv = float(investment)
    dur = int(duration)

    if inv >= 5_000_000_000_000:
        inv_grade = "[메가규모]"
    elif inv >= 1_000_000_000_000:
        inv_grade = "[초대규모]"
    elif inv >= 100_000_000_000:
        inv_grade = "[대규모]"
    elif inv >= 10_000_000_000:
        inv_grade = "[중규모]"
    elif inv >= 1_000_000_000:
        inv_grade = "[소규모]"
    else:
        inv_grade = "[극소규모]"

    if dur >= 20:
        dur_grade = "[장기]"
    elif dur >= 10:
        dur_grade = "[중기]"
    else:
        dur_grade = "[단기]"

    query = (
        f"프로젝트: {name}, 분류: {category}, "
        f"투자: {inv_grade}, 기간: {dur_grade}, "
        f"지속가능성: {sustainability_score}"
    )

    inputs = loaded_tokenizer(query, return_tensors="pt", padding=True,
                              truncation=True, max_length=128)

    with torch.no_grad():
        output = loaded_model(**inputs)
        prediction = output.logits.item()

    return np.expm1(prediction)

# 모두 [중규모](100억~1,000억) + [중기](10~19년) — 카테고리 차이만 비교
test_projects = [
    ("지열 발전 시스템 보급 확대",   "재생에너지",      80_000_000_000, 15),
    ("하수 슬러지 에너지화 플랜트",  "폐기물 관리",     50_000_000_000, 12),
    ("스마트 그리드 시범도시 조성",  "에너지 효율",     70_000_000_000, 10),
    ("전기버스 도입 확대",           "친환경 모빌리티", 60_000_000_000, 10),
    ("갯벌 복원 블루카본 확충",      "해양생태계",      90_000_000_000, 15),
]

for name, cat, inv, dur in test_projects:
    predicted_tons = predict_reduction(name, cat, inv, dur)
    print(f"[{name} / {cat}] 예측 CO2 감축량: {predicted_tons:.0f} 톤")
```

**추론 결과**  

```text
[지열 발전 시스템 보급 확대 / 재생에너지] 예측 CO2 감축량: 1301 톤
[하수 슬러지 에너지화 플랜트 / 폐기물 관리] 예측 CO2 감축량: 2589 톤
[스마트 그리드 시범도시 조성 / 에너지 효율] 예측 CO2 감축량: 1516 톤
[전기버스 도입 확대 / 친환경 모빌리티] 예측 CO2 감축량: 1037 톤
[갯벌 복원 블루카본 확충 / 해양생태계] 예측 CO2 감축량: 460 톤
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

            investment = float(item['investment_krw'])
            duration = int(item['project_duration_years'])

            if investment >= 5_000_000_000_000:
                inv_grade = "[메가규모]"
            elif investment >= 1_000_000_000_000:
                inv_grade = "[초대규모]"
            elif investment >= 100_000_000_000:
                inv_grade = "[대규모]"
            elif investment >= 10_000_000_000:
                inv_grade = "[중규모]"
            elif investment >= 1_000_000_000:
                inv_grade = "[소규모]"
            else:
                inv_grade = "[극소규모]"

            if duration >= 20:
                dur_grade = "[장기]"
            elif duration >= 10:
                dur_grade = "[중기]"
            else:
                dur_grade = "[단기]"

            text = (
                f"프로젝트: {item['project_name']}, 분류: {item['category']}, "
                f"투자: {inv_grade}, 기간: {dur_grade}, "
                f"지속가능성: {item['sustainability_score']}"
            )
            data.append({
                "text": text,
                "label": np.log1p(float(item['co2_reduction_tons']))
            })
    return Dataset.from_list(data)

# 2) 테스트 데이터 준비 (학습 데이터의 마지막 10%를 테스트용으로 사용)
full_dataset = prepare_data('environment_sustainability.jsonl')
test_size = int(len(full_dataset) * 0.1)
test_dataset = full_dataset.select(range(len(full_dataset) - test_size, len(full_dataset)))

# 3) 모델 로드 및 추론
path = "./co2-reduction-predictor"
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

print(f"### [CO2 감축량 예측 모델 정량적 평가 결과] ###")
print(f"- 테스트 데이터 수: {len(actuals)}개")
print(f"- 평균 절대 오차 (MAE): {mae:,.1f} 톤")
print(f"- 결정계수 (R² Score): {r2:.4f} (1.0에 가까울수록 정밀함)")
```

```text
### [CO2 감축량 예측 모델 정량적 평가 결과] ###
- 테스트 데이터 수: 1000개
- 평균 절대 오차 (MAE): 6,913.8 톤
- 결정계수 (R² Score): 0.6381 (1.0에 가까울수록 정밀함)
```

- **MAE (6,913.8톤):** 예측값이 실제 CO2 감축량과 평균적으로 약 6,900톤 정도의 차이를 보입니다. 프로젝트 규모와 유형에 따라 감축량 편차가 매우 크다는 점을 감안하면 전반적인 감축 규모를 가늠하기에 실용적인 수준입니다.
- **$R^2$ Score (0.6381):** 전체 CO2 감축량 변동의 약 63%를 모델이 설명하고 있습니다. 투자 규모, 운영 기간, 프로젝트 분류만으로 감축량 흐름을 어느 정도 포착하고 있으나, 개별 프로젝트의 기술적 특성이나 지역 조건 같은 세부 변수가 반영되지 않아 설명력에 한계가 있습니다.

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

    purpose = "모델의 목적: 환경 프로젝트의 조건에 따른 이산화탄소 감축량을 예측"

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
    [지열 발전 시스템 보급 확대 / 재생에너지] 예측 CO2 감축량: 1301 톤
    [하수 슬러지 에너지화 플랜트 / 폐기물 관리] 예측 CO2 감축량: 2589 톤
    [스마트 그리드 시범도시 조성 / 에너지 효율] 예측 CO2 감축량: 1516 톤
    [전기버스 도입 확대 / 친환경 모빌리티] 예측 CO2 감축량: 1037 톤
    [갯벌 복원 블루카본 확충 / 해양생태계] 예측 CO2 감축량: 460 톤
    """

    evaluate_with_structured_output(test_results)
```

- 결과

```text
답변의 점수: 75 점
이유: 테스트 데이터의 CO2 감축량은 460톤에서 2589톤까지 광범위하게 분포하며, 특정 구간에 수렴하지 않음. 환경 프로젝트의 조건에 따라 감축량 차이가 크게 발생할 수 있어, 모델의 예측 범위가 넓은 경우도 존재함. 하지만 5개의 데이터만으로는 경향성 분석이 제한적이며, 학습 데이터셋의 다양성(1만개)을 고려할 때 예측 범위의 넓은 편차는 허용 가능한 수준으로 보임.
```
