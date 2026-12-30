# SSAFY 16기 관통 프로젝트

SSAFY 16기 과정에서 진행한 관통 프로젝트를 한곳에 모은 저장소입니다.
Python 데이터 처리에서 시작해 Bootstrap 화면 구성, Django 웹 서비스, REST API, 비동기 통신, Vue 데이터 시각화까지 단계적으로 구현했습니다.

## 프로젝트 목록

| 회차 | 주제 | 주요 구현 | 기술 | 팀원 |
|:---:|---|---|---|---|
| [01](./01-pjt) | 도서 데이터 분석 | JSON 파일 처리, 도서 분류·정렬·할인율 계산 | Python | 기대상, 김동민 |
| [02](./02-pjt) | 도서 API 수집과 AI 활용 | 도서 API 수집, 생성형 AI 분류·요약, 음성 파일 변환 | Python, Requests, OpenAI, gTTS | 기대상, 김보미 |
| [03](./03-pjt) | 도서 서비스 반응형 화면 | 내비게이션, 베스트셀러·AI 추천·장르별 목록, 메인 페이지 | HTML, CSS, Bootstrap | 기대상, 한윤지 |
| [04](./04-pjt) | ThRead: 도서 관리 서비스 | 회원 인증, 도서 CRUD, Wikipedia·AI 기반 작가 정보 | Django, OpenAI | 기대상, 강태욱 |
| [05](./05-pjt) | 토스증권 댓글 수집·전처리·증강 | 댓글 크롤링, 데이터 정제, LLM 필터링·문장 증강 | Django, Selenium, Pandas, OpenAI | 기대상, 김수민 |
| [06](./06-pjt) | ThRead: 독서 커뮤니티 | 커스텀 회원 모델, 도서·쓰레드 관리, 팔로우·좋아요 | Django | 기대상, 나예원 |
| [07](./07-pjt) | AI 도서 추천 서비스 | 도서 추천, 표지 이미지 생성·분석, Guardrail | Django, FastAPI, Pydantic | 기대상, 최준혁 |
| [08](./08-pjt) | 도서 커뮤니티 REST API | 카테고리·도서·게시글·댓글 API, Serializer 설계 | Django REST Framework | - |
| [10](./10-pjt) | ThRead: 비동기 통신 | 새로고침 없는 팔로우·좋아요·댓글·장르 필터 | Django, JavaScript, Axios | 기대상, 곽서연 |
| [11](./11-pjt) | 부동산 데이터 시각화 | 분류·추이·관계 차트 대시보드, 매물 목록, 커뮤니티 | Vue 3, Chart.js, ECharts, Vite | 기대상, 곽서연 |

## 기술 스택

- **Language:** Python, JavaScript, HTML, CSS
- **Backend:** Django, Django REST Framework, FastAPI
- **Frontend:** Vue 3, Vue Router, Bootstrap 5, Axios
- **Data:** Pandas, Selenium, Chart.js, Apache ECharts
- **AI:** OpenAI SDK, GMS API

## 실행 방법

프로젝트마다 실행 환경이 다르므로 각 폴더의 README를 참고해 주세요.

AI 기능에는 별도의 API 키가 필요합니다. 키는 `.env` 파일로 관리하며 저장소에는 포함하지 않습니다.
