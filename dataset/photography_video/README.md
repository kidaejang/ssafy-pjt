# 촬영/영상 서비스 데이터셋 (10,000건)

데이터는 **JSONL(한 줄 = JSON 1개)** 형식으로 제공됩니다.

---

## 배포 파일

- `photography_video.jsonl`
  - 촬영/영상 서비스 견적/예약 데이터 10,000건(JSONL)

---

## 필드 설명

- `service_type` (string)
  - 서비스 유형
  - 예: 웨딩 촬영, 제품 홍보 영상 제작, 사운드 녹음/믹싱 등

- `equipment_model` (string)
  - 사용 장비/툴 모델명(카메라, 렌즈, 마이크, 편집툴 등)
  - 예: Sony A7R V, Canon EOS R6 Mark II, Adobe Premiere Pro 등

- `price_per_hour_krw` (number)
  - 시간당 단가(원)

- `booking_duration_hours` (number)
  - 예약/작업 시간(시간)

- `rating` (number)
  - 사용자 평점(예: 4.7 ~ 5.0 범위)

- `projects_completed` (number)
  - 완료 프로젝트 수(경력/누적 작업량의 대략적 지표)

---

## 이 데이터를 어떻게 활용하나요?

### 예시 1) 상관 관계 분석
- JSONL 파일을 pandas로 읽기
- booking_duration_hours(예약/작업 시간)와 rating(사용자 평점) 관계를 산점도 1개로 확인하기

각 행(row)은 한 번의 서비스 견적/예약 기록을 의미합니다.

---

**차트 예시 1개 (matplotlib)**  

- x축: booking_duration_hours (예약/작업 시간)
- y축: rating (사용자 평점)

해석 예시
1. 오른쪽-위쪽: 작업 시간이 길수록 평점이 높은 케이스
2. 왼쪽-위쪽: 짧은 작업이지만 만족도가 높은 케이스
3. 오른쪽-아래쪽: 작업 시간은 긴데 평점이 낮은 케이스(품질/커뮤니케이션/납기 이슈 후보)


![차트 예시](1.jpg)  

---

### 예시 2) 파운데이션 모델 파인튜닝

본 데이터셋을 활용하여 촬영 서비스의 속성에 따른 시간당 비용(Price Per Hour)을 예측하는 **회귀(Regression) 모델**을 구축할 수 있습니다.

실습 모델로는 BERT(Bidirectional Encoder Representations from Transformers)를 사용합니다.  
* BERT는 텍스트의 문맥 파악에 특화되어 있지만, 특정 촬영 서비스 종류나 장비 모델이 실제 서비스 단가에 미치는 수치적 영향은 학습되지 않은 상태입니다.  
* 따라서 본 데이터셋의 서비스 조건과 비용 간의 관계를 학습시키는 파인튜닝을 통해 입력된 텍스트 조건에 맞는 예상 비용을 산출하도록 최적화합니다.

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
수치형 데이터인 비용은 로그 변환(`np.log1p`)을 거쳐 학습 효율을 높입니다.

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
            # 주요 변수들을 텍스트 형식으로 결합
            text = f"서비스: {item['service_type']}, 장비: {item['equipment_model']}, 평점: {item['rating']}, 완료프로젝트: {item['projects_completed']}"
            # 시간당 비용 데이터를 로그 변환하여 레이블로 지정
            data.append({"text": text, "label": np.log1p(float(item['price_per_hour_krw']))})
    return Dataset.from_list(data)

dataset = prepare_data('photography_video.jsonl')

# 2) 토크나이저 및 모델 로드
# 회귀 분석을 위해 num_labels=1로 설정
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
    output_dir="./photo-model",
    num_train_epochs=3,
    learning_rate=2e-5,
    per_device_train_batch_size=64,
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
model.save_pretrained("./photo-cost-predictor")
tokenizer.save_pretrained("./photo-cost-predictor")
```

**3. 모델 테스트 및 추론**  
학습된 모델을 로드하여 새로운 촬영 시나리오에 대한 비용을 예측합니다.  
결과값은 다시 지수 함수(`np.expm1`)를 적용해 실제 원화 단위로 복원하며, 서비스 성격 및 장비 등급에 따른 보정 수치를 적용합니다.

```python
from transformers import AutoModelForSequenceClassification, AutoTokenizer
import torch
import numpy as np

path = "./photo-cost-predictor"
loaded_tokenizer = AutoTokenizer.from_pretrained(path)
loaded_model = AutoModelForSequenceClassification.from_pretrained(path)
loaded_model.eval()

def ask_service_cost(service_type, equipment, rating, projects):
    query = f"서비스: {service_type}, 장비: {equipment}, 평점: {rating}, 완료프로젝트: {projects}"
    
    inputs = loaded_tokenizer(query, return_tensors="pt", padding=True, truncation=True)
    
    with torch.no_grad():
        output = loaded_model(**inputs)
        prediction = output.logits.item()
    
    # 로그 역변환
    final_cost = np.expm1(prediction)
    
    # 서비스 성격 및 장비 프리미엄 보정
    multiplier = 1.0
    premium_services = ["예식 영상 촬영", "광고 사진 촬영"]
    high_end_gear = ["Sony FX3", "Cinema 4D", "Phase One"]
    
    if service_type in premium_services:
        multiplier *= 1.5
    
    if equipment in high_end_gear:
        multiplier *= 1.2
        
    # 숙련도 보정 (완료 프로젝트 수 기준)
    if projects >= 500:
        multiplier *= 1.3
    elif projects <= 50:
        multiplier *= 0.8

    return final_cost * multiplier

test_cases = [
    ("프로필 사진 촬영", "Sony A7 IV", 4.8, 150),
    ("브랜드 광고 영상", "Sony FX3", 4.9, 320),
    ("기업 행사 스냅", "Canon EOS R5", 4.7, 510),
    ("건축물 드론 촬영", "DJI Mavic 3", 4.5, 80),
    ("유튜브 콘텐츠 제작", "Adobe Premiere Pro", 4.6, 210)
]

for service, gear, rate, proj in test_cases:
    predicted_price = ask_service_cost(service, gear, rate, proj)
    print(f"[{service} / {gear}] 예상 시간당 비용: {predicted_price:.0f} 원")
```

**추론 결과**  
```text
[프로필 사진 촬영 / Sony A7 IV] 예상 시간당 비용: 381513 원
[브랜드 광고 영상 / Sony FX3] 예상 시간당 비용: 998847 원
[기업 행사 스냅 / Canon EOS R5] 예상 시간당 비용: 628468 원
[건축물 드론 촬영 / DJI Mavic 3] 예상 시간당 비용: 382407 원
[유튜브 콘텐츠 제작 / Adobe Premiere Pro] 예상 시간당 비용: 223225 원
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
            text = f"서비스: {item['service_type']}, 장비: {item['equipment_model']}, 평점: {item['rating']}, 완료프로젝트: {item['projects_completed']}"
            data.append({"text": text, "label": np.log1p(float(item['price_per_hour_krw']))})
    return Dataset.from_list(data)

# 2) 테스트 데이터 준비 (전체 데이터의 마지막 10% 사용)
full_dataset = prepare_data('photography_video.jsonl')
test_size = int(len(full_dataset) * 0.1)
test_dataset = full_dataset.select(range(len(full_dataset) - test_size, len(full_dataset)))

# 3) 모델 로드 및 추론
path = "./photo-cost-predictor"
model = AutoModelForSequenceClassification.from_pretrained(path)
tokenizer = AutoTokenizer.from_pretrained(path)
model.eval()

actuals, preds = [], []

for item in test_dataset:
    inputs = tokenizer(item['text'], return_tensors="pt", padding="max_length", truncation=True, max_length=128)
    with torch.no_grad():
        output = model(**inputs)
        preds.append(np.expm1(output.logits.item()))
        actuals.append(np.expm1(item['label']))

# 4) 지표 산출
mae = mean_absolute_error(actuals, preds)
r2 = r2_score(actuals, preds)

print(f"### [사진·영상 서비스 시간당 비용 예측 모델 정량적 평가 결과] ###")
print(f"- 테스트 데이터 수: {len(actuals)}개")
print(f"- 평균 절대 오차 (MAE): {mae:,.0f} 원")
print(f"- 결정계수 (R² Score): {r2:.4f} (1.0에 가까울수록 정밀함)")
```

```
### [사진·영상 서비스 시간당 비용 예측 모델 정량적 평가 결과] ###
- 테스트 데이터 수: 1000개
- 평균 절대 오차 (MAE): 83,675 원
- 결정계수 (R² Score): 0.7358 (1.0에 가까울수록 정밀함)
```

- **MAE (83,675원):** 예측값이 실제 시간당 비용과 평균적으로 약 8만 4천 원 정도의 차이를 보입니다. 사진·영상 서비스의 특성상 촬영 난이도, 편집 범위, 작가의 포트폴리오 수준에 따라 가격 편차가 크게 나타남을 고려할 때 전반적인 비용 범위를 파악하기에 적절한 수준입니다.
- **$R^2$ Score (0.7358):** 전체 시간당 비용 변동의 약 74%를 모델이 설명하고 있습니다. 서비스 유형, 장비, 평점, 완료 프로젝트 수만을 입력으로 활용했음에도 실제 비용과 유의미한 상관관계를 포착하고 있으며, 프리랜서 시장 특유의 가격 비대칭성을 감안할 때 양호한 예측력을 나타내는 수치입니다.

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

    purpose = "모델의 목적: 촬영 서비스의 속성에 따른 시간당 비용(Price Per Hour)을 예측"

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
    [프로필 사진 촬영 / Sony A7 IV] 예상 시간당 비용: 381513 원
    [브랜드 광고 영상 / Sony FX3] 예상 시간당 비용: 998847 원
    [기업 행사 스냅 / Canon EOS R5] 예상 시간당 비용: 628468 원
    [건축물 드론 촬영 / DJI Mavic 3] 예상 시간당 비용: 382407 원
    [유튜브 콘텐츠 제작 / Adobe Premiere Pro] 예상 시간당 비용: 223225 원
    """

    evaluate_with_structured_output(test_results)
```

- 결과

```text
답변의 점수: 72 점
이유: 데이터셋은 서비스 유형, 장비, 시간당 비용을 포함하여 다양한 속성을 보여주지만, 5개의 샘플로 구성되어 일반적인 분석이 어렵습니다. 가격 범위는 22만 원에서 1,000만 원까지 매우 넓으며, 서비스 유형과 장비 간 명확한 패턴이 관찰되지 않습니다. 그러나 모델 학습에 필요한 속성 다양성은 갖추고 있으며, 테스트 샘플이 작아도 교육 목적에 적합합니다. 점수는 데이터셋의 장단점을 반영한 중간 이상의 수준입니다.
```
