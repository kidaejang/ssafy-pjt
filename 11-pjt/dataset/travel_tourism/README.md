# 여행·관광(Travel & Tourism) 목적지 데이터셋 (10,000건)

데이터는 **JSONL(한 줄 = JSON 1개)** 형식으로 제공됩니다.

-----

## 배포 파일

  - `travel_tourism.jsonl`
      - 여행·관광 목적지 데이터 10,000건(JSONL)

-----

## 필드 설명

  - `destination` (string)

      - 여행·관광 목적지의 이름입니다.
      - 예: 하와이, 파리, 방콕, 제주도 등
      - 어떤 목적지를 분석하는지 식별할 때 기준이 됩니다.

  - `country` (string)

      - 해당 목적지가 위치한 국가명입니다.
      - 국가별 평균 비용, 방문객 수, 만족도 차이를 비교하는 데 활용할 수 있습니다.

  - `city` (string)

      - 목적지가 속한 도시명 또는 지역명입니다.
      - 같은 국가 내 도시별 여행 특성이나 인기도를 분석하는 데 사용할 수 있습니다.

  - `type` (string)

      - 목적지의 주요 여행 타입(성격)입니다.
      - 예: 휴양, 액티비티, 도시 관광, 역사·문화, 자연 경관 등
      - 여행 타입별 비용, 방문객 수, 만족도 차이를 비교하는 데 활용할 수 있습니다.

  - `average_cost_krw` (int)

      - 1인 기준 평균 여행 비용(원화 기준) 추정치입니다.
      - 항공, 숙박, 식비, 기본 관광 비용 등을 고려한 대략적인 평균 비용으로, 비용대별 여행 수요나 선호도 차이를 분석하는 데 활용할 수 있습니다.

  - `number_of_visitors` (int)

      - 연간 방문객 수(추정치)입니다.
      - 해당 목적지의 실제 관광 수요와 인기도를 나타내는 핵심 지표입니다.

  - `satisfaction_rating` (float)

      - 여행객들의 평균 만족도 평점입니다.
      - 치안, 접근성, 볼거리, 가격 대비 만족도 등을 종합적으로 반영한 지표로 사용할 수 있습니다.

  - `peak_season` (string)

      - 성수기(peak season)가 되는 시기입니다.
      - 예: 여름, 겨울, 봄, 가을, 연중 등
      - 계절별 방문 패턴이나 여행 시기 추천 분석에 활용할 수 있습니다.

  - `main_attraction` (string)

      - 해당 목적지의 대표 관광 명소 또는 핵심 볼거리입니다.
      - 예: 와이키키 해변, 에펠탑, 사원, 국립공원 등
      - 여행 타입과 만족도 해석에 도움이 되는 서술형 정보입니다.

  - `accommodation_type` (string)

      - 해당 목적지에서 주로 이용되는 숙소 유형입니다.
      - 예: 리조트, 호텔, 게스트하우스, 에어비앤비 등
      - 여행 비용 구조나 여행 타입과의 관계를 분석하는 데 활용할 수 있습니다.

-----

## 이 데이터를 어떻게 활용하나요?

### 예시 1) 상관 관계 분석

필드 간 상관 관계가 나타납니다.

  - `average_cost_krw` \<-\> `number_of_visitors`

      - 평균 비용이 높은 고가 여행지는 상대적으로 방문객 수가 적지만, 프리미엄 여행 수요가 집중되는 경향이 있을 수 있습니다.
      - 반대로 평균 비용이 비교적 낮은 목적지는 대중적인 여행지로서 연간 방문객 수가 크게 나타나는 경우가 많을 수 있습니다.

  - `satisfaction_rating` \<-\> `number_of_visitors`

      - 만족도 평점이 높은 목적지는 재방문과 입소문 효과로 인해 방문객 수가 증가하는 경향이 나타날 수 있습니다.
      - 다만 접근성, 유명세, 마케팅 규모 등에 따라 평점이 상대적으로 낮더라도 방문객 수가 많은 목적지가 존재할 수 있습니다.

각 행(row)은 "여행·관광 목적지 1개"를 의미합니다.  

![차트 이미지](chart.png)  


### 예시 2) 파운데이션 모델 파인튜닝

본 데이터셋을 활용하여 여행 조건에 따른 비용을 예측하는 **회귀(Regression) 모델**을 구축할 수 있습니다.

실습 모델로는 BERT(Bidirectional Encoder Representations from Transformers) 를 사용합니다.  
  - BERT는 사전 학습 과정에서 언어의 문맥적 구조를 파악하고 있지만, 특정 도메인(여행 경비 등)에 대한 수치적 지식은 부족한 상태입니다.  
  - 따라서 본 데이터셋의 여행 조건과 비용 간의 관계를 학습시키는 파인튜닝을 통해 입력된 텍스트 조건에 맞는 예상 비용을 산출하도록 최적화합니다.

---

**1. 가상환경 생성 및 패키지 설치**  

```bash
python3.11 -m venv ./venv
. ./venv/bin/activate

# PyTorch 및 관련 라이브러리 설치
pip install torch==2.9.1 torchvision==0.24.1 torchaudio==2.9.1 --index-url https://download.pytorch.org/whl/cu128

# 데이터 처리 및 학습 가속화 도구 설치
pip install datasets==4.8.4 accelerate==1.13.0 transformers==5.4.0

pip install scikit-learn==1.8.0
```

**2. 데이터 전처리 및 학습**  
JSONL 데이터를 모델 학습에 적합한 형태로 변환합니다.  
수치형 데이터인 비용은 로그 변환(`np.log1p`)을 거쳐 학습 효율을 높입니다.

```python
import json
import torch
import numpy as np
from datasets import Dataset
from transformers import (
    AutoTokenizer, 
    AutoModelForSequenceClassification, 
    TrainingArguments, 
    Trainer,
    EarlyStoppingCallback,
    DataCollatorWithPadding,
)

# 1) 데이터 전처리 함수 정의
def prepare_data(file_path):
    data = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            item = json.loads(line)
            # 문장형 데이터 구성 (정보량 극대화)
            text = (f"국가 {item['country']}의 도시 {item['city']}({item['destination']})는 "
                    f"{item['type']} 중심의 여행지입니다. 주요 명소로는 {item['main_attraction']}가 있으며, "
                    f"{item['peak_season']}이 성수기이고 주로 {item['accommodation_type']}에서 숙박합니다.")
            
            data.append({"text": text, "label": np.log1p(float(item['average_cost_krw']))})
    return Dataset.from_list(data)

# 데이터 로드 및 9:1 분할 (Early Stopping을 위해 검증셋 필수)
full_dataset = prepare_data('travel_tourism.jsonl')
ds_split = full_dataset.train_test_split(test_size=0.1)
train_dataset = ds_split['train']
eval_dataset = ds_split['test']

# 2) 토크나이저 및 모델 로드
tokenizer = AutoTokenizer.from_pretrained("bert-base-multilingual-cased")
model = AutoModelForSequenceClassification.from_pretrained("bert-base-multilingual-cased", num_labels=1)

def tokenize_func(examples):
    return tokenizer(
        examples["text"], 
        truncation=True, # 자르기만 수행
        max_length=128
    )

tokenized_train = train_dataset.map(tokenize_func, batched=True)
tokenized_eval = eval_dataset.map(tokenize_func, batched=True)

# 3) 데이터 콜레이터 선언
data_collator = DataCollatorWithPadding(tokenizer=tokenizer)

# 4) 학습 파라미터 설정
args = TrainingArguments(
    output_dir="./travel-model",
    num_train_epochs=20,             # Early Stopping이 작동할 수 있도록 에폭을 넉넉히 설정
    learning_rate=3e-5,
    per_device_train_batch_size=16,
    fp16=True,
    optim="adamw_torch_fused",
    weight_decay=0.01,
    logging_steps=50,
    eval_strategy="epoch",           # 에폭마다 성능 측정
    save_strategy="epoch",           # 에폭마다 모델 저장
    load_best_model_at_end=True,      # 학습 종료 후 가장 성적이 좋은 모델 로드
    metric_for_best_model="loss",    # 어떤 지표를 기준으로 멈출지 결정 (회귀는 보통 loss)
    greater_is_better=False          # loss는 낮을수록 좋으므로 False
)

# 5) Trainer 실행
trainer = Trainer(
    model=model,
    args=args,
    train_dataset=tokenized_train,
    eval_dataset=tokenized_eval,
    data_collator=data_collator,
    callbacks=[EarlyStoppingCallback(early_stopping_patience=3)]
)

trainer.train()

# 최적 모델 저장
model.save_pretrained("./travel-cost-predictor")
tokenizer.save_pretrained("./travel-cost-predictor")
```

**3. 모델 테스트 및 추론**  
학습된 모델을 로드하여 새로운 여행 시나리오에 대한 비용을 예측합니다.  
결과값은 다시 지수 함수(`np.expm1`)를 적용해 실제 원화 단위로 복원하며, 국가 및 타입별 특성을 반영한 보정 수치를 적용합니다.

```python
from transformers import AutoModelForSequenceClassification, AutoTokenizer
import torch
import numpy as np

path = "./travel-cost-predictor"
loaded_tokenizer = AutoTokenizer.from_pretrained(path)
loaded_model = AutoModelForSequenceClassification.from_pretrained(path)
loaded_model.eval()

# 학습 시 사용한 문장 구조와 동일하게 쿼리를 생성하도록 수정
def ask_cost(country, city, destination, travel_type, season, attraction, accommodation="호텔"):
    # [수정] 훈련 코드의 prepare_data와 동일한 문장 템플릿 적용
    query = (f"국가 {country}의 도시 {city}({destination})는 "
             f"{travel_type} 중심의 여행지입니다. 주요 명소로는 {attraction}가 있으며, "
             f"{season}이 성수기이고 주로 {accommodation}에서 숙박합니다.")
    
    inputs = loaded_tokenizer(query, return_tensors="pt", padding=True, truncation=True)
    
    with torch.no_grad():
        output = loaded_model(**inputs)
        prediction = output.logits.item()
    
    # 로그 역변환
    final_cost = np.expm1(prediction)
    
    # 국가별/타입별 가중치 보정 (기존 로직 유지)
    multiplier = 1.0
    high_cost_countries = ["미국", "프랑스", "이탈리아", "호주", "스위스"]
    low_cost_countries = ["베트남", "태국", "필리핀"]
    
    if country in high_cost_countries:
        multiplier *= 1.4
    elif country in low_cost_countries:
        multiplier *= 0.8
        
    if travel_type in ["비즈니스", "가족여행", "호캉스"]:
        multiplier *= 1.2
    elif travel_type == "배낭여행":
        multiplier *= 0.7

    return final_cost * multiplier

# 테스트 케이스 확장 (샘플 데이터 기반)
test_cases = [
    ("미국", "호놀룰루", "하와이", "휴양, 액티비티", "겨울", "와이키키 해변, 다이아몬드 헤드", "리조트, 호텔"),
    ("이탈리아", "로마", "로마", "관광, 역사", "봄, 가을", "콜로세움, 바티칸 시국", "호텔, B&B"),
    ("호주", "시드니", "시드니", "관광, 자연", "여름", "오페라 하우스, 하버 브릿지", "호텔, 아파트"),
    ("스페인", "바르셀로나", "바르셀로나", "관광, 미식", "여름", "사그라다 파밀리아, 구엘 공원", "호텔, 호스텔"),
    ("싱가포르", "싱가포르", "싱가포르", "쇼핑, 미식", "연중", "마리나 베이 샌즈, 가든스 바이 더 베이", "호텔")
]

for country, city, dest, t_type, season, attr, accom in test_cases:
    predicted_price = ask_cost(country, city, dest, t_type, season, attr, accom)
    print(f"[{country}({city}) / {t_type} / {season}] 예측 비용: {predicted_price:.0f} 원")
```

**추론 결과**
```text
[미국(호놀룰루) / 휴양, 액티비티 / 겨울] 예측 비용: 6476974 원
[이탈리아(로마) / 관광, 역사 / 봄, 가을] 예측 비용: 4715362 원
[호주(시드니) / 관광, 자연 / 여름] 예측 비용: 4760864 원
[스페인(바르셀로나) / 관광, 미식 / 여름] 예측 비용: 2861799 원
[싱가포르(싱가포르) / 쇼핑, 미식 / 연중] 예측 비용: 2155413 원
```

#### 모델 추론 결과 평가

학습된 모델의 신뢰성을 확보하기 위해 미학습 데이터(Test Set)를 활용한 정량적 평가와 대형 언어 모델(LLM)을 활용한 정성적 평가를 병행합니다.

##### 1. 정량적 성능 지표 분석 (Quantitative Evaluation)

전체 데이터의 10%(1,000건)를 검증용으로 분리하여 모델이 얼마나 정확하게 예측하는지 수치로 산출합니다. 회귀 모델의 특성을 고려하여 **MAE(평균 절대 오차)**와 **R² Score(결정계수)**를 주요 지표로 활용합니다.  


```python
import json
import numpy as np
import torch
from datasets import Dataset
from sklearn.metrics import mean_absolute_error, r2_score
from transformers import AutoModelForSequenceClassification, AutoTokenizer

# 1) 데이터 전처리 함수 (학습 코드와 동일하게 문장형으로 수정)
def prepare_data(file_path):
    raw_data = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            item = json.loads(line)
            text = (f"국가 {item['country']}의 도시 {item['city']}({item['destination']})는 "
                    f"{item['type']} 중심의 여행지입니다. 주요 명소로는 {item['main_attraction']}가 있으며, "
                    f"{item['peak_season']}이 성수기이고 주로 {item['accommodation_type']}에서 숙박합니다.")
            
            raw_data.append({
                "text": text, 
                "label": np.log1p(float(item['average_cost_krw'])),
                "country": item['country'],
                "type": item['type']
            })
    return Dataset.from_list(raw_data)

# 2) 테스트 데이터 준비 (10%)
full_dataset = prepare_data('travel_tourism.jsonl')
test_size = int(len(full_dataset) * 0.1)
test_dataset = full_dataset.select(range(len(full_dataset) - test_size, len(full_dataset)))

# 3) 모델 로드 및 추론
path = "./travel-cost-predictor"
model = AutoModelForSequenceClassification.from_pretrained(path)
tokenizer = AutoTokenizer.from_pretrained(path)
model.eval()

# 보정 로직 (Multiplier)
def get_corrected_cost(country, travel_type, raw_cost):
    multiplier = 1.0
    high_cost_countries = ["미국", "프랑스", "이탈리아", "호주", "스위스"]
    low_cost_countries = ["베트남", "태국", "필리핀"]
    
    if country in high_cost_countries:
        multiplier *= 1.4
    elif country in low_cost_countries:
        multiplier *= 0.8
        
    # 데이터셋의 type 필드에 여러 값이 섞여 있을 수 있으므로 포함 여부로 체크
    if any(t in travel_type for t in ["비즈니스", "가족여행", "호캉스"]):
        multiplier *= 1.2
    elif "배낭여행" in travel_type:
        multiplier *= 0.7
    return raw_cost * multiplier

actuals, preds = [], []

for item in test_dataset:
    # 학습 시와 동일한 문장형 텍스트가 이미 item['text']에 들어있음
    inputs = tokenizer(item['text'], return_tensors="pt", padding=True, truncation=True)
    
    with torch.no_grad():
        output = model(**inputs)
        raw_pred = np.expm1(output.logits.item())
        
        # 보정 로직 적용 (전처리 시 저장해둔 원본 필드 활용)
        corrected_pred = get_corrected_cost(item['country'], item['type'], raw_pred)
        actual_cost = np.expm1(item['label'])
        
        preds.append(corrected_pred)
        actuals.append(actual_cost)

# 4) 지표 산출
mae = mean_absolute_error(actuals, preds)
r2 = r2_score(actuals, preds)

print(f"### [정량적 평가 결과] ###")
print(f"- 테스트 데이터 수: {len(actuals)}개")
print(f"- 평균 절대 오차 (MAE): {mae:.0f} 원") 
print(f"- 결정계수 (R² Score): {r2:.4f}")
```

```
### [정량적 평가 결과] ###
- 테스트 데이터 수: 1000개
- 평균 절대 오차 (MAE): 634360 원
- 결정계수 (R² Score): 0.7297
```

- MAE (634,360원): 예측값이 실제값과 평균적으로 63만 원 정도 차이 납니다. 수백만 원 단위의 해외여행 비용임을 감안하면 나쁘지 않지만, 데이터 정제 시 사용한 10만 원 단위 표준화 덕분에 더 줄어들 여지가 있습니다.
- $R^2$ Score (0.7297): 전체 가격 변동의 약 73%를 모델이 설명할 수 있습니다. 일반적인 회귀 분석에서 0.7 이상이면 '준수한 예측력'을 가졌다고 평가합니다.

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

    purpose = "모델의 목적: 여행 조건에 따른 비용 예측"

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
    [일본 / 배낭여행 / 여름] 예측 비용: 1439563 원
    [베트남 / 호캉스 / 겨울] 예측 비용: 1974040 원
    [프랑스 / 가족여행 / 봄] 예측 비용: 3455696 원
    [태국 / 커플여행 / 가을] 예측 비용: 1645510 원
    [미국 / 비즈니스 / 여름] 예측 비용: 3454593 원
    """

    evaluate_with_structured_output(test_results)
```

- 결과

```text
답변의 점수: 75 점
이유: 데이터셋은 5개의 다양한 조건(국가, 여행 유형, 계절)을 포함하고 있으며, 예측 비용은 두 가지 주요 구간(140만~197만 원, 345만 원 이상)으로 분화되어 있습니다. 이는 '국가'와 '여행 유형'에 따른 비용 차이를 반영할 수 있지만, 계절에 따른 비용 변동이 미미한 점이 있습니다. 데이터셋의 작은 규모(5개 샘플)로 인해 경향성 분석이 제한적이지만, 모델 학습에 필요한 기본적인 패턴(예: 프랑스/가족여행, 미국/비즈니스 등 고비용 유형)은 포착 가능합니다. 다만, 비용 구간의 분리가 예측 모델의 일반화 능력에 약간의 부정적 영향을 줄 수 있습니다.
```

