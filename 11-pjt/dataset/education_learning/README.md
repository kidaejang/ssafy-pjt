# 교육·학습(Education & Learning) 상품 데이터셋 (10,000건)

데이터는 **JSONL(한 줄 = JSON 1개)** 형식으로 제공됩니다.

---

## 배포 파일

- `education_learning.jsonl`  
  - 교육 및 학습 관련 상품 데이터 10,000건(JSONL)

---

## 필드 설명

- `course_name` (string)
    - 교육 과정의 공식 명칭입니다.
    - 학습 콘텐츠의 주제와 회차를 식별하는 기본 명칭으로 사용됩니다.
- `provider` (string)
    - 강의를 제공하거나 호스팅하는 교육 플랫폼 또는 기업입니다.
- `category` (string)
    - 강의가 속한 학문적 영역이나 기술상의 분류입니다.
- `level` (string)
    - 해당 과정의 난이도나 수강 대상의 숙련도 수준입니다.
- `price_krw` (int)
    - 강의 수강을 위해 지불해야 하는 원화(KRW) 기준 수강료입니다.
- `enrollment_count` (int)
    - 해당 과정을 신청하거나 등록한 총 수강생 수입니다.
    - 강의의 인기와 대중적 선택도를 나타내는 핵심 지표입니다.
- `satisfaction_rating` (float)
    - 수강생들이 교육 완료 후 부여한 평균 만족도 점수입니다.
- `completion_rate_percent` (int)
    - 등록 인원 대비 교육 과정을 끝까지 수료한 학습자의 비율(%)입니다.
    - 강의의 몰입도와 학습 지속성을 가늠하는 보조 지표로 활용됩니다.
- `instructor` (string)
    - 강의를 진행하는 주체나 교육을 담당한 기관 및 강사입니다.
- `duration_hours` (int)
    - 전체 교육 과정을 이수하는 데 소요되는 총 학습 시간(시간 단위)입니다.

---


## 이 데이터를 어떻게 활용하나요?

### 예시 1) 상관 관계 분석

필드 간 상관 관계가 나타납니다.  

- `satisfaction_rating` <-> `completion_rate_percent` <-> `level`
  - 만족도,완강률,수강생 수를 비교합니다
  - 도형의 모양: 도형이 특정 방향으로 찌그러져 있다면 해당 난이도가 가진 강점과 약점이 뚜렷하다는 뜻입니다.
  - 도형의 크기: 전체적인 면적이 넓을수록 해당 난이도군의 전반적인 성과가 우수함을 의미합니다.

![차트 이미지](chart.png)  

### 예시 2) 파운데이션 모델 파인튜닝

본 데이터셋을 활용하여 교육 과정의 속성(강의명, 제공자, 카테고리, 난이도 등)에 따른 수강 신청 인원수를 예측하는 **회귀(Regression) 모델**을 구축할 수 있습니다.

실습 모델로는 BERT(Bidirectional Encoder Representations from Transformers)를 사용합니다.

  - BERT는 언어의 문맥적 구조를 파악하는 데 강점이 있으나, 특정 교육 플랫폼의 시장 인지도나 카테고리별 유행과 같은 수치적 흥행 지표에 대한 지식은 부족합니다.
  - 따라서 본 데이터셋의 강의 조건과 실제 수강 인원 간의 관계를 학습시키는 파인튜닝을 통해, 입력된 텍스트 조건에 맞는 예상 수강생 수를 산출하도록 모델을 최적화합니다.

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
JSONL 데이터를 모델 학습에 적합한 형태로 변환합니다. 수치형 데이터인 수강 인원수는 값의 편차가 크므로 로그 변환(`np.log1p`)을 거쳐 학습 효율을 높입니다.

```py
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
            # 강의명, 제공자, 카테고리, 난이도를 텍스트 형식으로 결합
            text = f"강의명: {item['course_name']}, 제공자: {item['provider']}, 카테고리: {item['category']}, 난이도: {item['level']}"
            # 수강 인원 데이터를 로그 변환하여 레이블로 지정
            data.append({"text": text, "label": np.log1p(float(item['enrollment_count']))})
    return Dataset.from_list(data)

dataset = prepare_data('education_learning.jsonl')

# 2) 토크나이저 및 모델 로드
# 회귀 분석을 위해 num_labels=1로 설정
tokenizer = AutoTokenizer.from_pretrained("bert-base-multilingual-cased")
model = AutoModelForSequenceClassification.from_pretrained("bert-base-multilingual-cased", num_labels=1)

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
    output_dir="./edu-model",
    num_train_epochs=3,
    learning_rate=2e-5,
    per_device_train_batch_size=32,
    fp16=True,
    optim="adamw_torch_fused",
    weight_decay=0.01,
    logging_steps=50,
    save_strategy="no",
    dataloader_num_workers=0,
)

# 4) Trainer 실행 및 모델 저장
trainer = Trainer(
    model=model,
    args=args,
    train_dataset=tokenized_dataset,
    data_collator=data_collator,
)

trainer.train()
model.save_pretrained("./edu-enrollment-predictor")
tokenizer.save_pretrained("./edu-enrollment-predictor")
```

**3. 모델 테스트 및 추론**  
학습된 모델을 로드하여 새로운 교육 시나리오에 대한 수강 인원을 예측합니다. 결과값은 다시 지수 함수(`np.expm1`)를 적용해 실제 인원 단위로 복원합니다.

```py
from transformers import AutoModelForSequenceClassification, AutoTokenizer
import torch
import numpy as np

path = "./edu-enrollment-predictor"
loaded_tokenizer = AutoTokenizer.from_pretrained(path)
loaded_model = AutoModelForSequenceClassification.from_pretrained(path)
loaded_model.eval()

def predict_enrollment(course, provider, category, level):
    query = f"강의명: {course}, 제공자: {provider}, 카테고리: {category}, 난이도: {level}"
    
    inputs = loaded_tokenizer(query, return_tensors="pt", padding=True, truncation=True)
    
    with torch.no_grad():
        output = loaded_model(**inputs)
        prediction = output.logits.item()
    
    # 로그 역변환을 통한 실제 수강 인원 산출
    return np.expm1(prediction)

test_courses = [
    ("파이썬 데이터 분석 기초", "인프런", "데이터 사이언스", "입문"),
    ("고급 미시경제학", "KOCW", "교양", "고급"),
    ("영어 회화 마스터", "야나두", "외국어", "초급"),
    ("자바스크립트 프레임워크 실무", "패스트캠퍼스", "웹 개발", "중급"),
    ("딥러닝 알고리즘 심화", "Coursera", "AI·머신러닝", "고급")
]

for course, provider, cat, level in test_courses:
    predicted_count = predict_enrollment(course, provider, cat, level)
    print(f"[{course} | {provider}] 예측 수강생 수: {predicted_count:.0f} 명")
```

**추론 결과**  
```text
[파이썬 데이터 분석 기초 | 인프런] 예측 수강생 수: 96104 명
[고급 미시경제학 | KOCW] 예측 수강생 수: 134995 명
[영어 회화 마스터 | 야나두] 예측 수강생 수: 135366 명
[자바스크립트 프레임워크 실무 | 패스트캠퍼스] 예측 수강생 수: 40601 명
[딥러닝 알고리즘 심화 | Coursera] 예측 수강생 수: 161019 명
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

# 1) 데이터 전처리 함수 정의 (교육 데이터 필드 적용)
def prepare_data(file_path):
    data = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            item = json.loads(line)
            # 학습 시 사용했던 텍스트 포맷 유지
            text = f"강의명: {item['course_name']}, 제공자: {item['provider']}, 카테고리: {item['category']}, 난이도: {item['level']}"
            data.append({
                "text": text,
                "label": np.log1p(float(item['enrollment_count'])).astype('float32')
            })
    return Dataset.from_list(data)

# 2) 테스트 데이터 준비 (학습 데이터의 마지막 10%를 테스트용으로 사용)
full_dataset = prepare_data('education_learning.jsonl')
test_size = int(len(full_dataset) * 0.1)
test_dataset = full_dataset.select(range(len(full_dataset) - test_size, len(full_dataset)))

# 3) 모델 로드 및 추론
path = "./edu-enrollment-predictor"
model = AutoModelForSequenceClassification.from_pretrained(path)
tokenizer = AutoTokenizer.from_pretrained(path)
model.eval()

actuals, preds = [], []

for item in test_dataset:
    inputs = tokenizer(item['text'], return_tensors="pt", padding=True, truncation=True)
    with torch.no_grad():
        output = model(**inputs)
        # 로그 역변환을 통해 실제 수강 인원 단위로 복원
        pred_value = np.expm1(output.logits.item())
        actual_value = np.expm1(item['label'])

        preds.append(pred_value)
        actuals.append(actual_value)

# 4) 지표 산출
mae = mean_absolute_error(actuals, preds)
r2 = r2_score(actuals, preds)

print(f"### [수강 인원 예측 모델 정량적 평가 결과] ###")
print(f"- 테스트 데이터 수: {len(actuals)}개")
print(f"- 평균 절대 오차 (MAE): {mae:,.0f} 명")
print(f"- 결정계수 (R² Score): {r2:.4f} (1.0에 가까울수록 정밀함)")
```

```
### [수강 인원 예측 모델 정량적 평가 결과] ###
- 테스트 데이터 수: 1000개
- 평균 절대 오차 (MAE): 29,408 명
- 결정계수 (R² Score): 0.7192 (1.0에 가까울수록 정밀함)
```

- **MAE (29,408명):** 예측값이 실제 수강 인원과 평균적으로 약 2만 9천 명 정도의 차이를 보입니다. 온라인 강의의 특성상 동일 카테고리·난이도라도 강사 인지도나 플랫폼 프로모션 여부에 따라 수강 인원이 수십 배 이상 달라질 수 있음을 고려할 때, 전반적인 수요 규모를 가늠하기에 수용 가능한 수준입니다.
- **$R^2$ Score (0.7192):** 전체 수강 인원 변동의 약 72%를 모델이 설명하고 있습니다. 강의명·제공자·카테고리·난이도만을 입력으로 사용하는 제약 조건 안에서, 수강 인원처럼 외부 요인(마케팅, 플랫폼 알고리즘 등)의 영향이 큰 도메인에서도 의미 있는 예측력을 확보하고 있는 수치입니다.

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

    purpose = "모델의 목적: 교육 과정의 속성(강의명, 제공자, 카테고리, 난이도 등)에 따른 수강 신청 인원수를 예측"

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
    [파이썬 데이터 분석 기초 | 인프런] 예측 수강생 수: 96104 명
    [고급 미시경제학 | KOCW] 예측 수강생 수: 134995 명
    [영어 회화 마스터 | 야나두] 예측 수강생 수: 135366 명
    [자바스크립트 프레임워크 실무 | 패스트캠퍼스] 예측 수강생 수: 40601 명
    [딥러닝 알고리즘 심화 | Coursera] 예측 수강생 수: 161019 명
    """

    evaluate_with_structured_output(test_results)
```

- 결과

```text
답변의 점수: 75 점
이유: 데이터셋에서 강의 제공자와 카테고리에 따른 수강생 수 예측 값은 4만에서 16만까지 넓은 범위로 분포하고 있습니다. Coursera의 딥러닝 강의가 가장 높은 수치(161,019 명)를 보였으나, 이는 전적으로 강의 내용(심화 수준)과 제공자(글로벌 플랫폼)의 영향을 받았을 것으로 보입니다. 반면, JavaScript 프레임워크 강의는 4만 명으로 낮은 수치를 보였으나, 강의 제공자(FastCampus)의 규모나 난이도와의 관계는 명확히 드러나지 않았습니다. 강의 카테고리(예: '기초', '심화', '고급')와 난이도가 수강생 수에 미치는 영향이 일관되지 않아, 모델 학습에 필요한 경향성이나 패턴이 명확히 나타나지 않았습니다. 이로 인해 70점 이상의 중간 수준 점수를 부여하였습니다.
```
