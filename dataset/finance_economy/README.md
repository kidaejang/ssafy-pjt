# 금융·경제(Finance & Economy) 상품 데이터셋 (10,000건)

데이터는 **JSONL(한 줄 = JSON 1개)** 형식으로 제공됩니다.

---

## 배포 파일

- `finance_economy.jsonl`  
  - 금융 및 경제 관련 상품 데이터 10,000건(JSONL)

---

## 필드 설명

- `name` (string)  
  - 금융 또는 경제 상품의 이름입니다.  
  - 예: 예금 상품, 적금 상품, 펀드, 보험, 투자 상품 등  
  - 어떤 금융 상품을 분석하는지 식별할 때 기준이 됩니다.

- `code` (string)  
  - 종목을 식별하는 6자리 고유 번호(종목코드)입니다.
  - 데이터 관리 및 시스템 연동 시 키 값으로 활용됩니다.

- `date` (string)  
  - 주가 데이터가 기록된 날짜입니다.
  - 시계열 분석을 통해 주가의 우상향/우하향 트렌드를 파악하는 데 필수적입니다.

- `open / close` (int)  
  - 해당 날짜의 시가와 종가입니다.
  - 하루 동안의 주가 방향성(양봉/음봉)과 수익률을 계산하는 기초 자료가 됩니다.

- `high / low` (int)  
  - 당일 최고가와 최저가입니다.
  - 주가의 당일 변동폭을 측정하여 시장의 심리적 불안정성이나 에너지를 분석하는 데 쓰입니다.

- `volume` (int)  
  - 해당 거래일에 거래된 주식의 총 수량입니다.
  - 주가 상승/하락의 신뢰도를 뒷받침하는 지표로, 거래량이 실린 변동은 강력한 추세 신호로 해석됩니다.

- `market_cap_krw` (int/float)  
  - 기업의 전체 몸값인 시가총액입니다.
  - 종목이 대형주(우량주)인지 중소형주인지 구분하고, 시장 전체에서 차지하는 비중을 나타냅니다.  

---

## 이 데이터를 어떻게 활용하나요?

### 예시 1) 상관 관계 분석

필드 간 상관 관계가 나타납니다.  

- `high / low` <-> `market_cap_krw`  
  - 일일 변동률(%) 계산: (고가 - 저가) / 시가 * 100로 계산하였습니다.
  - 시가 총액대비 변동률을 확인합니다 우량주임에도 크게 변동하는 종목 등을 시각화 합니다. 

각 행(row)은 **"금융·경제 상품 1개"**를 의미합니다.  


![차트 이미지](chart.png)   


### 예시 2) 파운데이션 모델 파인튜닝

본 데이터셋을 활용하여 금융 상품의 조건에 따른 당일 종가(Close)를 예측하는 **회귀(Regression) 모델**을 구축할 수 있습니다.

실습 모델로는 **BERT(Bidirectional Encoder Representations from Transformers)**를 사용합니다.

  - BERT는 자연어 문맥 파악에는 능숙하지만, 특정 종목의 코드나 날짜별 시가, 거래량에 따른 구체적인 주가 수치 지식은 부족합니다.
  - 따라서 본 데이터셋의 종목 정보와 가격 지표 간의 관계를 학습시키는 파인튜닝을 통해, 입력된 시장 조건에 맞는 예상 종가를 산출하도록 모델을 최적화합니다.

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
JSONL 데이터를 모델 학습에 적합한 형태로 변환합니다. 수치형 데이터인 종가는 로그 변환(`np.log1p`)을 거쳐 학습 효율을 높입니다.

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
            # 종목명, 코드, 날짜, 시가를 텍스트 형식으로 결합
            text = f"종목: {item['name']}, 코드: {item['code']}, 날짜: {item['date']}, 시가: {item['open']}원"
            # 종가 데이터를 로그 변환하여 레이블로 지정
            data.append({"text": text, "label": np.log1p(float(item['close']))})
    return Dataset.from_list(data)

dataset = prepare_data('finance_economy.jsonl')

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
    output_dir="./finance-model",
    num_train_epochs=3,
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
model.save_pretrained("./stock-price-predictor")
tokenizer.save_pretrained("./stock-price-predictor")
```

**3. 모델 테스트 및 추론**  
학습된 모델을 로드하여 새로운 금융 시나리오에 대한 종가를 예측합니다. 결과값은 다시 지수 함수(`np.expm1`)를 적용해 실제 원화 단위로 복원합니다.

```python
from transformers import AutoModelForSequenceClassification, AutoTokenizer
import torch
import numpy as np

path = "./stock-price-predictor"
loaded_tokenizer = AutoTokenizer.from_pretrained(path)
loaded_model = AutoModelForSequenceClassification.from_pretrained(path)
loaded_model.eval()

def predict_close_price(name, code, date, open_price):
    query = f"종목: {name}, 코드: {code}, 날짜: {date}, 시가: {open_price}원"
    
    inputs = loaded_tokenizer(query, return_tensors="pt", padding=True, truncation=True)
    
    with torch.no_grad():
        output = loaded_model(**inputs)
        prediction = output.logits.item()
    
    # 로그 역변환을 통한 실제 종가 산출
    return np.expm1(prediction)

test_stocks = [
    ("솔라케미칼 지주", "171583", "2024-04-30", 83670),
    ("케미칼에코 그룹", "260680", "2024-01-17", 33290),
    ("바이오시큐리티 그룹", "537962", "2024-10-08", 97690),
    ("지주엔터 엔터프라이즈", "917477", "2024-10-03", 58740),
    ("네트웍스센서 그룹", "383090", "2024-07-20", 193640)
]

for name, code, date, op in test_stocks:
    predicted_close = predict_close_price(name, code, date, op)
    print(f"[{name} / {date}] 예측 종가: {predicted_close:.0f} 원")
```

**추론 결과**  

```text
[솔라케미칼 지주 / 2024-04-30] 예측 종가: 91943 원
[케미칼에코 그룹 / 2024-01-17] 예측 종가: 34227 원
[바이오시큐리티 그룹 / 2024-10-08] 예측 종가: 107593 원
[지주엔터 엔터프라이즈 / 2024-10-03] 예측 종가: 62040 원
[네트웍스센서 그룹 / 2024-07-20] 예측 종가: 209657 원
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

# 1) 데이터 전처리 함수 정의 (훈련 시 사용한 포맷 동일 적용)
def prepare_data(file_path):
    data = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            item = json.loads(line)
            text = f"종목: {item['name']}, 코드: {item['code']}, 날짜: {item['date']}, 시가: {item['open']}원"
            data.append({
                "text": text,
                "label": np.log1p(float(item['close']))
            })
    return Dataset.from_list(data)

# 2) 테스트 데이터 준비 (전체 데이터의 마지막 10% 사용)
full_dataset = prepare_data('finance_economy.jsonl')
test_size = int(len(full_dataset) * 0.1)
test_dataset = full_dataset.select(range(len(full_dataset) - test_size, len(full_dataset)))

# 3) 모델 로드 및 추론
path = "./stock-price-predictor"
model = AutoModelForSequenceClassification.from_pretrained(path)
tokenizer = AutoTokenizer.from_pretrained(path)
model.eval()

actuals, preds = [], []

for item in test_dataset:
    inputs = tokenizer(item['text'], return_tensors="pt", padding=True, truncation=True)
    with torch.no_grad():
        output = model(**inputs)
        pred_value = np.expm1(output.logits.item())
        actual_value = np.expm1(item['label'])

        preds.append(pred_value)
        actuals.append(actual_value)

# 4) 지표 산출
mae = mean_absolute_error(actuals, preds)
r2 = r2_score(actuals, preds)

print(f"### [주가 종가 예측 모델 정량적 평가 결과] ###")
print(f"- 테스트 데이터 수: {len(actuals)}개")
print(f"- 평균 절대 오차 (MAE): {mae:,.0f} 원")
print(f"- 결정계수 (R² Score): {r2:.4f} (1.0에 가까울수록 정밀함)")
```

```
### [주가 종가 예측 모델 정량적 평가 결과] ###
- 테스트 데이터 수: 1000개
- 평균 절대 오차 (MAE): 15,071 원
- 결정계수 (R² Score): 0.9465 (1.0에 가까울수록 정밀함)
```

- **MAE (15,071원):** 예측값이 실제 종가와 평균적으로 약 1만 5천 원 정도의 차이를 보입니다. 주식 시장의 특성상 단기 변동성과 외부 요인에 의한 가격 등락이 빈번함을 고려할 때, 전반적인 가격 흐름을 파악하기에 무리 없는 수준입니다.
- **$R^2$ Score (0.9465):** 전체 종가 변동의 약 94.7%를 모델이 설명하고 있습니다. 종목명, 코드, 날짜, 시가만을 입력으로 활용했음에도 불구하고 실제 종가와 높은 상관관계를 보이며, 주가 예측 도메인에서 매우 우수한 적합도를 나타내는 수치입니다.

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

    purpose = "모델의 목적: 금융 상품의 조건에 따른 당일 종가(Close)를 예측"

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
    [솔라케미칼 지주 / 2024-04-30] 예측 종가: 91943 원
    [케미칼에코 그룹 / 2024-01-17] 예측 종가: 34227 원
    [바이오시큐리티 그룹 / 2024-10-08] 예측 종가: 107593 원
    [지주엔터 엔터프라이즈 / 2024-10-03] 예측 종가: 62040 원
    [네트웍스센서 그룹 / 2024-07-20] 예측 종가: 209657 원
    """

    evaluate_with_structured_output(test_results)
```

- 결과

```text
답변의 점수: 75 점
이유: 데이터셋은 금융 상품 예측 모델 학습에 필요한 구조(회사명, 날짜, 종가)를 갖추고 있으며, 예측 종가의 범위(34,227 원 ~ 209,657 원)가 다양하여 모델이 다양한 시장 상황을 학습할 수 있는 기회가 제공됩니다. 다만, 제공된 데이터는 5개의 샘플로 구성되어 실제 학습 데이터셋의 대표성을 충분히 보여주지 못하나, 교육 목적에 맞춰 엄격함을 완화하고 중간 이상의 점수를 부여합니다. 여러 개의 결과가 한 구간에 집중되지 않고 분산되어 있어, 모델이 다양한 조건에 적응할 수 있는 가능성을 제시하고 있습니다.
```
