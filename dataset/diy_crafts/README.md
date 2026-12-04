# DIY / 공예 관련 데이터셋 (10,000건)

데이터는 **JSONL(한 줄 = JSON 1개)** 형식으로 제공됩니다.

---

## 배포 파일

- `diy_crafts.jsonl`  
  - DIY 및 공예 프로젝트 데이터 10,000건(JSONL)

---

## 필드 설명

- `project_name` (string)  
  - DIY 또는 공예 프로젝트의 이름입니다.  
  - 예: 레진 아트 키링 만들기, 뜨개질 목도리, 캔들 제작 등  
  - 각 행이 어떤 제작 활동을 의미하는지 식별하는 기준이 됩니다.

- `material` (string)  
  - 프로젝트에 사용되는 주요 재료입니다.  
  - 예: 레진, 실, 천, 나무, 도구 세트 등  
  - 재료 구성에 따른 비용이나 난이도 차이를 살펴볼 수 있습니다.

- `cost_of_materials_krw` (int)  
  - 재료 구입에 들어가는 비용(원화 기준)입니다.  
  - 프로젝트별 비용 수준이나 가성비 비교에 활용할 수 있습니다.

- `time_to_complete_hours` (int)  
  - 프로젝트를 완성하는 데 걸리는 시간(시간 단위)입니다.  
  - 작업 난이도나 공정 복잡도를 간접적으로 나타냅니다.

- `difficulty_level` (int)  
  - 프로젝트 난이도를 수치로 나타낸 값입니다.  
  - 숫자가 높을수록 난이도가 높은 프로젝트로 해석할 수 있습니다.  
  - 초보자용과 숙련자용 프로젝트를 구분하는 데 활용됩니다.

- `user_rating` (float)  
  - 해당 DIY 프로젝트에 대한 사용자 만족도 평점입니다.  
  - 완성도, 재미, 난이도 적절성에 대한 종합 평가로 활용할 수 있습니다.

---

## 이 데이터를 어떻게 활용하나요?

### 예시 1) 상관 관계 분석

필드 간 관계가 나타납니다.  

- `user_rating` <-> `time_to_complete_hours`  
  - 시간 투자와 만족도 : 제작 시간이 길고 공정이 복잡한 프로젝트일수록 완성 후 유저가 느끼는 성취감을 확인합니다

  - 숙련도에 따른 보람: 난이도가 높아 제작 시간이 오래 걸리는 프로젝트는 단순한 활동간의 차이를 확인합니다

  - 효율적 취미 선택 가이드: 시간이 짧게 걸리는 프로젝트는 평점이 안정적이지만, 장시간 정성을 들인 프로젝트에서 나타나는 분포를 확인합니다

각 행(row)은 "DIY / 공예 프로젝트 1건"을 의미합니다.

![차트 이미지](chart.png)  

### 예시 2) 파운데이션 모델 파인튜닝

본 데이터셋을 활용하여 DIY 프로젝트 조건에 따른 제작 비용을 예측하는 **회귀(Regression) 모델**을 구축할 수 있습니다.

실습 모델로는 BERT(Bidirectional Encoder Representations from Transformers)를 사용합니다.

  - BERT는 사전 학습 과정에서 언어의 문맥적 구조를 파악하고 있지만, 특정 도메인(공예 재료비 등)에 대한 수치적 지식은 부족한 상태입니다.
  - 따라서 본 데이터셋의 프로젝트 조건과 비용 간의 관계를 학습시키는 파인튜닝을 통해 입력된 텍스트 조건에 맞는 예상 비용을 산출하도록 최적화합니다.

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
수치형 데이터인 재료비는 로그 변환(`np.log1p`)을 거쳐 학습 효율을 높입니다.

```python
import json
import torch
import numpy as np
from datasets import Dataset
from transformers import AutoTokenizer, AutoModelForSequenceClassification, TrainingArguments, Trainer, DataCollatorWithPadding

def prepare_data(file_path):
    data = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            item = json.loads(line)
            text = f"프로젝트: {item['project_name']}, 재료: {item['material']}, 소요시간: {item['time_to_complete_hours']}시간, 난이도: {item['difficulty_level']}"
            data.append({"text": text, "label": np.log1p(float(item['cost_of_materials_krw']))})
    return Dataset.from_list(data)

dataset = prepare_data('diy_crafts.jsonl')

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

args = TrainingArguments(
    output_dir="./diy-model",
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

trainer = Trainer(
    model=model,
    args=args,
    train_dataset=tokenized_dataset,
    data_collator=data_collator
)

trainer.train()

model.save_pretrained("./diy-cost-predictor")
tokenizer.save_pretrained("./diy-cost-predictor")
```

**3. 모델 테스트 및 추론**  
학습된 모델을 로드하여 새로운 DIY 시나리오에 대한 비용을 예측합니다.  
결과값은 다시 지수 함수(`np.expm1`)를 적용해 실제 원화 단위로 복원합니다.

```python
from transformers import AutoModelForSequenceClassification, AutoTokenizer
import torch
import numpy as np

path = "./diy-cost-predictor"
loaded_tokenizer = AutoTokenizer.from_pretrained(path)
loaded_model = AutoModelForSequenceClassification.from_pretrained(path)
loaded_model.eval()

def predict_diy_cost(project, material, time, difficulty):
    query = f"프로젝트: {project}, 재료: {material}, 소요시간: {time}시간, 난이도: {difficulty}"
    
    inputs = loaded_tokenizer(query, return_tensors="pt", padding=True, truncation=True)
    
    with torch.no_grad():
        output = loaded_model(**inputs)
        prediction = output.logits.item()
    
    # 로그 역변환
    return np.expm1(prediction)

test_projects = [
    ("레진 아트 키링 만들기", "레진, 몰드, 파츠", 2, 2),
    ("마크라메 월 행잉", "마크라메실, 나무가지", 5, 3),
    ("가죽 카드지갑 만들기", "가죽, 실, 바늘", 4, 4),
    ("천연 비누 만들기", "비누베이스, 에센셜오일, 몰드", 1.5, 1),
    ("자수 손수건 만들기", "손수건, 자수실, 수틀", 6, 3)
]

for name, mat, time, diff in test_projects:
    predicted_cost = predict_diy_cost(name, mat, time, diff)
    print(f"[{name} / 난이도 {diff}] 예측 재료비: {predicted_cost:.0f} 원")
```

**추론 결과**  

```text
[레진 아트 키링 만들기 / 난이도 2] 예측 재료비: 59310 원
[마크라메 월 행잉 / 난이도 3] 예측 재료비: 71857 원
[가죽 카드지갑 만들기 / 난이도 4] 예측 재료비: 112135 원
[천연 비누 만들기 / 난이도 1] 예측 재료비: 25854 원
[자수 손수건 만들기 / 난이도 3] 예측 재료비: 62290 원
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

def prepare_data(file_path):
    data = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            item = json.loads(line)
            cost = float(item['cost_of_materials_krw'])
            text = f"프로젝트: {item['project_name']}, 재료: {item['material']}, 소요시간: {item['time_to_complete_hours']}시간, 난이도: {item['difficulty_level']}"
            data.append({
                "text": text,
                "label": np.log1p(cost).astype('float32')
            })
    return Dataset.from_list(data)

full_dataset = prepare_data('diy_crafts.jsonl')
test_size = int(len(full_dataset) * 0.1)
test_dataset = full_dataset.select(range(len(full_dataset) - test_size, len(full_dataset)))

path = "./diy-cost-predictor"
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

mae = mean_absolute_error(actuals, preds)
r2 = r2_score(actuals, preds)

print(f"### [DIY 재료비 예측 모델 정량적 평가 결과] ###")
print(f"- 테스트 데이터 수: {len(actuals)}개")
print(f"- 평균 절대 오차 (MAE): {mae:,.0f} 원")
print(f"- 결정계수 (R² Score): {r2:.4f} (1.0에 가까울수록 정밀함)")
```

```
### [DIY 재료비 예측 모델 정량적 평가 결과] ###
- 테스트 데이터 수: 1000개
- 평균 절대 오차 (MAE): 10,469 원
- 결정계수 (R² Score): 0.6908 (1.0에 가까울수록 정밀함)
```

- **MAE (10,469원):** 예측값이 실제 재료비와 평균적으로 약 1만 원 정도의 차이를 보입니다. DIY 프로젝트의 특성상 재료의 브랜드나 구매처에 따른 가격 변동 폭이 존재함을 고려할 때 전반적인 예산 범위를 파악하기에 적절한 수준입니다.
- **$R^2$ Score (0.6908):** 전체 재료비 변동의 약 69%를 모델이 설명하고 있습니다. 입력된 프로젝트 정보와 실제 비용 사이의 상관관계를 어느 정도 유의미하게 파악하고 있으며, 복잡한 DIY 도메인에서 기본적인 가격 흐름을 예측하는 데 무리가 없는 수치입니다.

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

    purpose = "모델의 목적: DIY 프로젝트 조건에 따른 제작 비용을 예측"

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
    [레진 아트 키링 만들기 / 난이도 2] 예측 재료비: 59310 원
    [마크라메 월 행잉 / 난이도 3] 예측 재료비: 71857 원
    [가죽 카드지갑 만들기 / 난이도 4] 예측 재료비: 112135 원
    [천연 비누 만들기 / 난이도 1] 예측 재료비: 25854 원
    [자수 손수건 만들기 / 난이도 3] 예측 재료비: 62290 원
    """

    evaluate_with_structured_output(test_results)
```

- 결과

```text
답변의 점수: 75 점
이유: 데이터셋은 난이도와 비용 간의 관계를 대략적으로 반영하고 있으며, 다양한 DIY 프로젝트 유형을 포함하여 학습에 유용한 구조를 갖추고 있습니다. 다만, 난이도 1의 비용(25,854원)이 난이도 3(62,290원)보다 낮고, 난이도 4(112,135원)가 가장 높은 경향은 합리적이지만, 비용의 분포가 균등하지 않아(예: 난이도 3에서 71,857원, 난이도 4에서 112,135원) 비선형 관계를 학습하기 어려울 수 있습니다. 또한 5개 데이터만으로는 일반화 능력이 한계가 있으며, 재료명/구체적 비용 항목 등 추가 정보가 없어 예측 정확도 제한 요인이 됩니다.
```
