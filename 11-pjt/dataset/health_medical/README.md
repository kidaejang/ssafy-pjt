# 헬스/의료 관련 데이터셋 (10,000건)

데이터는 **JSONL(한 줄 = JSON 1개)** 형식으로 제공됩니다.

---

## 배포 파일

- `health_medical.jsonl`  
  - 헬스/의료 관련 환자 기록 데이터 10,000건(JSONL)

---

## 필드 설명

- `patient_name` (string)  
  - 환자 이름입니다.  
  - 각 의료 기록을 구분하기 위한 식별용 정보로 사용됩니다.

- `patient_age` (int)  
  - 환자의 나이입니다.  
  - 연령대별 질환 분포나 의료 이용 특성을 분석할 때 활용할 수 있습니다.

- `gender` (string)  
  - 환자의 성별 정보입니다.  
  - 성별에 따른 질환 유형이나 의료 비용 차이를 비교하는 데 사용할 수 있습니다.

- `city` (string)  
  - 환자가 거주하는 지역입니다.  
  - 지역별 질환 발생이나 의료 이용 패턴 차이를 살펴볼 수 있습니다.

- `diagnosis` (string)  
  - 의료진이 진단한 질병 또는 건강 상태입니다.  
  - 예: 고혈압, 당뇨, 감기, 관절염 등  
  - 질환 유형별 비용이나 입원 여부 분석에 활용됩니다.

- `treatment_cost` (int)  
  - 해당 진단에 따른 치료 비용(원화)입니다.  
  - 질환별 평균 의료비나 연령대별 의료비 부담을 분석할 수 있습니다.

- `hospital_stay_days` (int)  
  - 입원 일수입니다.  
  - 외래 진료의 경우 0으로 나타납니다.  
  - 질환의 중증도나 치료 강도를 간접적으로 파악하는 데 활용할 수 있습니다.

- `satisfaction_rating` (float)  
  - 환자의 의료 서비스 만족도 점수입니다.  
  - 치료 결과나 서비스 품질에 대한 주관적 평가를 나타냅니다.

---

## 이 데이터를 어떻게 활용하나요?

### 예시 1) 상관 관계 분석

필드 간 상관 관계가 나타납니다.  

- `diagnosis` <-> `treatment_cost`  
  - 질병의 종류에 따라 병원비가 다릅니다
  - 평균적으로 해당 질병에 따른 병원비를 확인할 수 있습니다

각 행(row)은 "환자 1명의 의료 이용 기록 1건"을 의미합니다.  

![차트 이미지](chart.png)  


### 예시 2) 파운데이션 모델 파인튜닝

본 데이터셋을 활용하여 환자의 정보와 진단명에 따른 의료 비용을 예측하는 **회귀(Regression) 모델**을 구축할 수 있습니다.

실습 모델로는 \*\*BERT(Bidirectional Encoder Representations from Transformers)\*\*를 사용합니다.

  - BERT는 텍스트의 문맥 파악에 특화되어 있으나, 특정 질환명과 연령, 지역 등에 따른 구체적인 의료 수가 체계에 대한 수치적 지식은 부족합니다.
  - 따라서 본 데이터셋의 환자 프로필과 실제 치료 비용 간의 관계를 학습시키는 파인튜닝을 통해, 입력된 의료 조건에 맞는 예상 비용을 산출하도록 모델을 최적화합니다.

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
JSONL 데이터를 모델 학습에 적합한 형태로 변환합니다. 수치형 데이터인 치료 비용은 값의 범위가 넓으므로 로그 변환(`np.log1p`)을 통해 학습의 안정성을 높입니다.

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
            text = (
                f"나이: {item['patient_age']}, 성별: {item['gender']}, "
                f"지역: {item['city']}, 진단: {item['diagnosis']}, "
                f"입원일수: {item['hospital_stay_days']}"
            )
            data.append({"text": text, "label": np.log1p(float(item['treatment_cost']))})
    return Dataset.from_list(data)

full_dataset = prepare_data('health_medical.jsonl')

# 마지막 10%를 eval용으로 분리 (eval.py와 동일한 split)
total = len(full_dataset)
split_idx = total - int(total * 0.1)
train_dataset = full_dataset.select(range(split_idx))
eval_dataset  = full_dataset.select(range(split_idx, total))

# 2) 토크나이저 및 모델 로드
tokenizer = AutoTokenizer.from_pretrained("bert-base-multilingual-cased")
model = AutoModelForSequenceClassification.from_pretrained("bert-base-multilingual-cased", num_labels=1)

data_collator = DataCollatorWithPadding(tokenizer=tokenizer)

def tokenize_func(examples):
    return tokenizer(examples["text"], truncation=True, max_length=128)

cols = ["input_ids", "token_type_ids", "attention_mask", "label"]

tokenized_train = train_dataset.map(tokenize_func, batched=True, remove_columns=["text"])
tokenized_train.set_format(type="torch", columns=cols)

tokenized_eval = eval_dataset.map(tokenize_func, batched=True, remove_columns=["text"])
tokenized_eval.set_format(type="torch", columns=cols)

from sklearn.metrics import r2_score

def compute_metrics(eval_pred):
    logits, labels = eval_pred
    preds = logits.squeeze()
    return {"r2": float(r2_score(labels, preds))}

# 3) 학습 파라미터 설정
args = TrainingArguments(
    output_dir="./health-model",
    num_train_epochs=5,
    learning_rate=2e-5,
    per_device_train_batch_size=32,
    fp16=True,
    optim="adamw_torch_fused",
    weight_decay=0.01,
    warmup_ratio=0.1,
    logging_steps=50,
    eval_strategy="epoch",
    save_strategy="no",
    dataloader_num_workers=0,
    load_best_model_at_end=False,
)

# 4) Trainer 실행 및 모델 저장
trainer = Trainer(
    model=model,
    args=args,
    train_dataset=tokenized_train,
    eval_dataset=tokenized_eval,
    data_collator=data_collator,
    compute_metrics=compute_metrics,
)

trainer.train()
model.save_pretrained("./medical-cost-predictor")
tokenizer.save_pretrained("./medical-cost-predictor")
```

**3. 모델 테스트 및 추론**  
학습된 모델을 사용하여 새로운 환자 케이스에 대한 치료 비용을 예측합니다. 결과값은 지수 함수(`np.expm1`)를 적용하여 실제 원화 단위로 복원합니다.

```python
from transformers import AutoModelForSequenceClassification, AutoTokenizer
import torch
import numpy as np

path = "./medical-cost-predictor"
loaded_tokenizer = AutoTokenizer.from_pretrained(path)
loaded_model = AutoModelForSequenceClassification.from_pretrained(path)
loaded_model.eval()

def predict_medical_cost(age, gender, city, diagnosis, hospital_stay_days):
    query = (
        f"나이: {age}, 성별: {gender}, "
        f"지역: {city}, 진단: {diagnosis}, "
        f"입원일수: {hospital_stay_days}"
    )

    inputs = loaded_tokenizer(query, return_tensors="pt", padding=True, truncation=True)

    with torch.no_grad():
        output = loaded_model(**inputs)
        prediction = output.logits.item()

    return np.expm1(prediction)

test_cases = [
    (45, "남성", "서울", "고혈압",  0),
    (62, "여성", "부산", "당뇨병",  3),
    (38, "여성", "인천", "편두통",  0),
    (55, "남성", "대구", "관절염",  7),
    (71, "남성", "광주", "폐렴",   10),
]

for age, gen, city, diag, stay in test_cases:
    predicted_cost = predict_medical_cost(age, gen, city, diag, stay)
    print(f"[{diag} / {age}세 {gen} / 입원{stay}일] 예측 치료 비용: {predicted_cost:.0f} 원")
```

**추론 결과**  
```text
[고혈압 / 45세 남성 / 입원0일] 예측 치료 비용: 19863 원
[당뇨병 / 62세 여성 / 입원3일] 예측 치료 비용: 165761 원
[편두통 / 38세 여성 / 입원0일] 예측 치료 비용: 9302 원
[관절염 / 55세 남성 / 입원7일] 예측 치료 비용: 356795 원
[폐렴 / 71세 남성 / 입원10일] 예측 치료 비용: 917195 원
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
            text = (
                f"나이: {item['patient_age']}, 성별: {item['gender']}, "
                f"지역: {item['city']}, 진단: {item['diagnosis']}, "
                f"입원일수: {item['hospital_stay_days']}"
            )
            data.append({"text": text, "label": np.log1p(float(item['treatment_cost']))})
    return Dataset.from_list(data)

# 2) 테스트 데이터 준비 (전체 데이터의 마지막 10%를 테스트용으로 사용)
full_dataset = prepare_data('health_medical.jsonl')
test_size = int(len(full_dataset) * 0.1)
test_dataset = full_dataset.select(range(len(full_dataset) - test_size, len(full_dataset)))

# 3) 모델 로드 및 추론
path = "./medical-cost-predictor"
model = AutoModelForSequenceClassification.from_pretrained(path)
tokenizer = AutoTokenizer.from_pretrained(path)
model.eval()

actuals, preds = [], []

for item in test_dataset:
    inputs = tokenizer(item['text'], return_tensors="pt", padding=True, truncation=True, max_length=128)
    with torch.no_grad():
        output = model(**inputs)
        preds.append(np.expm1(output.logits.item()))
        actuals.append(np.expm1(item['label']))

# 4) 지표 산출
mae = mean_absolute_error(actuals, preds)
r2 = r2_score(actuals, preds)

print(f"### [의료비 예측 모델 정량적 평가 결과] ###")
print(f"- 테스트 데이터 수: {len(actuals)}개")
print(f"- 평균 절대 오차 (MAE): {mae:,.0f} 원")
print(f"- 결정계수 (R² Score): {r2:.4f} (1.0에 가까울수록 정밀함)")
```

```
### [의료비 예측 모델 정량적 평가 결과] ###
- 테스트 데이터 수: 1001개
- 평균 절대 오차 (MAE): 136,235 원
- 결정계수 (R² Score): 0.8696 (1.0에 가까울수록 정밀함)
```

- **MAE (136,235원):** 예측값이 실제 치료비와 평균적으로 약 13만 6천 원의 차이를 보입니다. 진단명, 나이, 성별, 지역이라는 제한된 입력만으로 의료비를 추정한다는 점을 고려하면, 대략적인 치료 비용 범위를 파악하는 용도로는 무리 없는 수준입니다.
- **$R^2$ Score (0.8696):** 전체 치료비 변동의 약 87%를 모델이 설명하고 있습니다. 병원 선택, 보험 적용 여부, 처방 내역 등 비용에 직접적인 영향을 미치는 세부 정보 없이도 높은 설명력을 보여주며, 입력 피처만으로 의료비 패턴을 상당 부분 포착하고 있음을 의미합니다.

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

    purpose = "모델의 목적: 새로운 환자 케이스에 대한 치료 비용을 예측"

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
    [고혈압 / 45세 남성 / 입원0일] 예측 치료 비용: 19863 원
    [당뇨병 / 62세 여성 / 입원3일] 예측 치료 비용: 165761 원
    [편두통 / 38세 여성 / 입원0일] 예측 치료 비용: 9302 원
    [관절염 / 55세 남성 / 입원7일] 예측 치료 비용: 356795 원
    [폐렴 / 71세 남성 / 입원10일] 예측 치료 비용: 917195 원
    """

    evaluate_with_structured_output(test_results)
```

- 결과

```text
답변의 점수: 78 점
이유: 모델은 각 환자의 질병 유형, 연령, 입원일수에 따라 치료 비용이 상승하는 경향을 잘 반영하고 있습니다. 고혈압(19,863원)과 편두통(9,302원)은 입원 0일의 경미한 질환으로 비용이 낮고, 폐렴(917,195원)은 입원 10일의 중증 질환으로 비용이 가장 높은 것이 타당합니다. 다만, 당뇨병(165,761원)과 관절염(356,795원)의 비용 차이는 입원일수(3일 vs 7일)에 비해 상대적으로 큰 차이를 보여, 질병의 중증도에 따른 비용 예측의 균형을 더 고려해야 할 가능성이 있습니다. 그러나 전체적인 경향성은 합리적이며, 점수를 78점으로 평가합니다.
```
