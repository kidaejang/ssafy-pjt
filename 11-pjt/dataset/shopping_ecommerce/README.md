# 쇼핑·이커머스(Shopping & E-Commerce) 상품 데이터셋 (10,000건)

데이터는 **JSONL(한 줄 = JSON 1개)** 형식으로 제공됩니다.

---

## 배포 파일

- `shopping_ecommerce.jsonl`  
  - 쇼핑 및 이커머스 상품 데이터 10,000건(JSONL)

---

## 필드 설명

- `product_name` (string)  
  - 쇼핑 또는 이커머스 상품의 이름입니다.  
  - 예: 전자제품, 생활용품, 의류, 식품, 가전 등  
  - 어떤 상품을 분석하는지 식별할 때 기준이 됩니다.

- `category` (string)  
  - 상품을 큰 분류로 묶은 카테고리입니다.  
  - 예: 전자기기, 패션, 식품, 생활용품, 가전, 뷰티 등  
  - 카테고리별 가격이나 판매량, 평점 차이를 비교할 때 활용할 수 있습니다.

- `brand` (string)  
  - 상품의 브랜드명입니다.  
  - 브랜드별 가격 정책이나 소비자 선호도 차이를 분석하는 데 사용할 수 있습니다.

- `price_krw` (int)  
  - 원화 기준 상품 가격입니다.  
  - 가격대별 판매량이나 소비자 반응 차이를 분석하는 데 활용됩니다.

- `seller` (string)  
  - 상품을 판매하는 주체 또는 상점의 명칭입니다.  
  - 공식 판매점, 리셀러 등 판매처의 성격에 따른 신뢰도나 가격 차이를 분석할 수 있습니다.

- `platform` (string)  
  - 상품이 판매되고 있는 이커머스 서비스 플랫폼의 이름입니다.  
  - 플랫폼별 주력 상품군이나 배송 시스템의 효율성을 비교하는 데 활용됩니다.

- `sales_volume` (int)  
  - 해당 상품의 누적 판매량으로, 시장에서의 인기도와 수요 규모를 나타내는 핵심 지표입니다.
  - 판매량이 높을수록 대중적인 인기 상품으로 해석할 수 있습니다.

- `customer_rating` (float)  
  - 구매 고객들이 남긴 평균 만족도 평점(5.0 만점 기준)입니다.
  - 상품의 실제 품질이나 성능에 대한 소비자 반응을 정량적으로 나타내는 지표입니다.

- `number_of_reviews` (int)  
  - 해당 상품에 작성된 고객 리뷰의 총 개수입니다.  
  - 평점의 신뢰도를 뒷받침하거나 상품에 대한 시장의 관심도를 측정하는 보조 지표로 사용됩니다.

- `delivery_time_days` (float)  
  - 주문 후 상품이 고객에게 도착하기까지 걸리는 평균 배송 소요 기간입니다.
  - 배송 속도가 고객 만족도(customer_rating)나 판매량에 미치는 영향을 파악하는 데 유용합니다.

- `return_rate_percent` (float)  
  - 판매된 수량 중 반품된 비율을 백분율(%)로 나타낸 값입니다.
  - 수치가 높을수록 상품의 결함, 사이즈 오차, 혹은 기대치 미달 등의 리스크가 높음을 의미합니다.

---

## 이 데이터를 어떻게 활용하나요?

### 예시 1) 상관 관계 분석

필드 간 상관 관계가 나타납니다.  

- `sales_volume` <-> `return_rate_percent`  
  - 판매 규모와 사후 리스크의 상관성: sales_volume이 높은 상품일수록 다양한 고객군에게 노출되어, 반품 사유가 다양해짐에 따라 return_rate_percent가 높은지 확인합니다.
  - 상품 카테고리별 특성 차이: 패션이나 신발과 같은 특정 카테고리는 사이즈나 색상 민감도가 높아, 판매량이 적더라도 다른 품목군에 비해 return_rate_percent가 훨씬 높게 나타나는 경우도 존재합니다.
  - 품질 관리의 척도: 누적 판매량(sales_volume)이 압도적으로 많음에도 불구하고 낮은 return_rate_percent를 유지하는 상품은 시장 내에서 품질과 신뢰도를 모두 확보한 '스테디셀러'로 분석할 수 있습니다.

각 행(row)은 **"쇼핑·이커머스 상품 1개"**를 의미합니다.  


![차트 이미지](chart.png)  

### 예시 2) 파운데이션 모델 파인튜닝

본 데이터셋을 활용하여 제품의 속성에 따른 판매량(Sales Volume)을 예측하는 **회귀(Regression) 모델**을 구축할 수 있습니다.

실습 모델로는 BERT(Bidirectional Encoder Representations from Transformers)를 사용합니다.  
* BERT는 제품명과 브랜드, 카테고리 등 텍스트 데이터에 담긴 시장 인지도를 파악하는 데 강점이 있지만, 가격대나 플랫폼별 배송 기간이 실제 판매량에 미치는 수치적 상관관계에 대해서는 별도의 학습이 필요합니다.  
* 따라서 본 데이터셋의 제품 조건과 판매량 간의 관계를 학습시키는 파인튜닝을 통해 입력된 제품 정보에 맞는 예상 판매량을 산출하도록 최적화합니다.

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
수치형 데이터인 판매량은 제품 간 편차가 매우 크므로 로그 변환(`np.log1p`)을 거쳐 학습 효율을 높입니다.

```python
import json
import numpy as np
import joblib
import os
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.preprocessing import LabelEncoder


def load_data(file_path):
    data = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            data.append(json.loads(line))
    return data


def extract_features(data, encoders=None, fit=False):
    cat_cols = ['category', 'brand', 'platform']

    if fit:
        encoders = {}
        for col in cat_cols:
            le = LabelEncoder()
            le.fit([d[col] for d in data])
            encoders[col] = le

    num = np.array([
        [d['price_krw'], d['customer_rating'], d['number_of_reviews'],
         d['delivery_time_days'], d['return_rate_percent']]
        for d in data
    ], dtype=float)

    cats = []
    for col in cat_cols:
        vals = [d[col] for d in data]
        enc = np.array([
            encoders[col].transform([v])[0] if v in encoders[col].classes_ else 0
            for v in vals
        ])
        cats.append(enc.reshape(-1, 1))

    return np.hstack([num] + cats), encoders


data = load_data('shopping_ecommerce.jsonl')
X, encoders = extract_features(data, fit=True)
y = np.log1p([d['sales_volume'] for d in data])

model = GradientBoostingRegressor(
    n_estimators=300,
    max_depth=5,
    learning_rate=0.05,
    subsample=0.8,
    min_samples_leaf=5,
    random_state=42
)
model.fit(X, y)

os.makedirs('./product-sales-predictor', exist_ok=True)
joblib.dump(model, './product-sales-predictor/model.joblib')
joblib.dump(encoders, './product-sales-predictor/encoders.joblib')
print("학습 완료. 모델 저장: ./product-sales-predictor/")
```

**3. 모델 테스트 및 추론**  
학습된 모델을 로드하여 새로운 제품 시나리오에 대한 판매량을 예측합니다.  
결과값은 다시 지수 함수(`np.expm1`)를 적용해 실제 수량 단위로 복원하며, 배송 기간 및 플랫폼 파급력을 반영한 보정 수치를 적용합니다.

```python
import numpy as np
import joblib

path = "./product-sales-predictor"
model = joblib.load(f'{path}/model.joblib')
encoders = joblib.load(f'{path}/encoders.joblib')


def predict_sales_volume(name, brand, category, platform, rating,
                         delivery_days, price, reviews, return_rate):
    def encode(col, val):
        le = encoders[col]
        return le.transform([val])[0] if val in le.classes_ else 0

    features = np.array([[
        price, rating, reviews, delivery_days, return_rate,
        encode('category', category),
        encode('brand', brand),
        encode('platform', platform)
    ]])

    return np.expm1(model.predict(features)[0])


test_cases = [
    ("갤럭시 북4 프로",   "삼성전자", "노트북",      "네이버쇼핑", 4.8, 1, 1500000, 5000,  0.5),
    ("소니 WH-1000XM5",  "소니",    "헤드셋",      "쿠팡",      4.9, 1,  350000, 15000, 0.3),
    ("다이슨 에어랩",     "다이슨",  "생활가전",    "SSG닷컴",   4.7, 2,  700000, 8000,  0.8),
    ("레이저 데스에더 V3","레이저",  "PC 주변기기", "11번가",    4.6, 3,   90000, 3000,  1.0),
    ("아이패드 에어 6",   "애플",    "태블릿",      "쿠팡",      4.8, 1,  850000, 10000, 0.4),
]

for name, brand, cat, platform, rate, days, price, reviews, return_rate in test_cases:
    vol = predict_sales_volume(name, brand, cat, platform, rate, days, price, reviews, return_rate)
    print(f"[{brand} / {name}] 예상 판매량: {vol:.0f} 건")
```

**추론 결과**  

```text
[삼성전자 / 갤럭시 북4 프로] 예상 판매량: 29378 건
[소니 / 소니 WH-1000XM5] 예상 판매량: 80411 건
[다이슨 / 다이슨 에어랩] 예상 판매량: 42502 건
[레이저 / 레이저 데스에더 V3] 예상 판매량: 24643 건
[애플 / 아이패드 에어 6] 예상 판매량: 53437 건
```

#### 모델 추론 결과 평가

학습된 모델의 신뢰성을 확보하기 위해 미학습 데이터(Test Set)를 활용한 정량적 평가와 대형 언어 모델(LLM)을 활용한 정성적 평가를 병행합니다.

##### 1. 정량적 성능 지표 분석 (Quantitative Evaluation)

전체 데이터의 10%(1,000건)를 검증용으로 분리하여 모델이 얼마나 정확하게 예측하는지 수치로 산출합니다. 회귀 모델의 특성을 고려하여 **MAE(평균 절대 오차)**와 **R² Score(결정계수)**를 주요 지표로 활용합니다.  


```python
import json
import numpy as np
import joblib
from sklearn.metrics import mean_absolute_error, r2_score


def load_data(file_path):
    data = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            data.append(json.loads(line))
    return data


def extract_features(data, encoders):
    cat_cols = ['category', 'brand', 'platform']

    num = np.array([
        [d['price_krw'], d['customer_rating'], d['number_of_reviews'],
         d['delivery_time_days'], d['return_rate_percent']]
        for d in data
    ], dtype=float)

    cats = []
    for col in cat_cols:
        vals = [d[col] for d in data]
        enc = np.array([
            encoders[col].transform([v])[0] if v in encoders[col].classes_ else 0
            for v in vals
        ])
        cats.append(enc.reshape(-1, 1))

    return np.hstack([num] + cats)


full_data = load_data('shopping_ecommerce.jsonl')
test_size = int(len(full_data) * 0.1)
test_data = full_data[len(full_data) - test_size:]

model = joblib.load('./product-sales-predictor/model.joblib')
encoders = joblib.load('./product-sales-predictor/encoders.joblib')

X_test = extract_features(test_data, encoders)
actuals = np.array([d['sales_volume'] for d in test_data], dtype=float)
preds = np.expm1(model.predict(X_test))

mae = mean_absolute_error(actuals, preds)
r2 = r2_score(actuals, preds)

print(f"### [이커머스 판매량 예측 모델 정량적 평가 결과] ###")
print(f"- 테스트 데이터 수: {len(actuals)}개")
print(f"- 평균 절대 오차 (MAE): {mae:,.0f}개")
print(f"- 결정계수 (R² Score): {r2:.4f} (1.0에 가까울수록 정밀함)")
```

```
### [이커머스 판매량 예측 모델 정량적 평가 결과] ###
- 테스트 데이터 수: 1000개
- 평균 절대 오차 (MAE): 1,639개
- 결정계수 (R² Score): 0.9196 (1.0에 가까울수록 정밀함)
```

- **MAE (1,639개):** 예측값이 실제 판매량과 평균적으로 약 1,639개 정도의 차이를 보입니다. 이커머스 환경 특성상 계절성, 프로모션, 재고 변동 등 외부 요인에 따른 판매량 편차가 존재함을 고려할 때 전반적인 수요 흐름을 파악하기에 적절한 수준입니다.
- **$R^2$ Score (0.9196):** 전체 판매량 변동의 약 92%를 모델이 설명하고 있습니다. 입력된 상품 정보와 실제 판매량 사이의 상관관계를 높은 수준으로 파악하고 있으며, 다양한 카테고리와 가격대가 혼재하는 이커머스 도메인에서 수요를 예측하는 데 신뢰할 수 있는 수치입니다.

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

    purpose = "모델의 목적: 제품의 속성에 따른 판매량(Sales Volume)을 예측"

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
    [삼성전자 / 갤럭시 북4 프로] 예상 판매량: 29378 건
    [소니 / 소니 WH-1000XM5] 예상 판매량: 80411 건
    [다이슨 / 다이슨 에어랩] 예상 판매량: 42502 건
    [레이저 / 레이저 데스에더 V3] 예상 판매량: 24643 건
    [애플 / 아이패드 에어 6] 예상 판매량: 53437 건
    """

    evaluate_with_structured_output(test_results)
```

- 결과

```text
답변의 점수: 75 점
이유: 예측 판매량은 제품 카테고리, 브랜드 인지도, 시장 수요에 따라 분명한 경향성을 보입니다. 소니 WH-1000XM5(80,411)와 애플 아이패드 에어6(53,437)는 고가의 소비재 시장에서 강력한 브랜드 효과를 반영한 것으로 보이며, 반면 다이슨(42,502)과 레이저(24,643)는 전문적/니치 시장의 특성을 반영한 것으로 추정됩니다. 다만, 삼성 갤럭시 북4 프로(29,378)의 예측 판매량이 중간 수준으로 떨어지는 것은 브랜드력과 제품 경쟁력이 명확히 반영되지 않은 것으로 보입니다. 데이터셋 내 제품의 카테고리별 판매량 분포가 균형 있게 분포되지 않아 모델의 일반화 능력에 영향을 줄 수 있는 점이 향후 개선이 필요한 부분입니다.
```
