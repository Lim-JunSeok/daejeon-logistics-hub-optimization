# 🚚 대전 트램 건설 시나리오 기반 강건 물류거점 입지 최적화

**"인구는 있는데, 창고는 없다. 트램 공사 중에도, 개통 후에도 제 역할을 하는 물류거점은 어디인가?"**

대전 도시철도 2호선(트램) 건설로 도시 구조가 바뀌는 상황에서, **공사 중**과 **개통 후** 두 시나리오 모두에서
안정적으로 기능하는 물류거점 후보지를 공공데이터와 **강건 최적화(minimax regret MCLP)** 로 도출한 프로젝트입니다.

> 2026 물류데이터·AI 활용 및 분석 아이디어 공모전 (지정3: 도시 변화 대응) · 팀 프로젝트 (팀장)

---

## 1. Project Overview

- **문제 인식**: 인구 1위 서구(약 47만 명, 대전의 32%)에는 등록 물류창고가 **0곳**, 인구가 가장 적은 대덕구에 25곳 중 **13곳(52%)** 이 몰려 있음.
  기존 창고는 고속도로 IC 접근성 중심으로 입지가 정해져 현재 인구 분포와 트램 건설을 반영하지 못함
- **목표**: 특정 시점의 최적해가 아니라, **두 시나리오 모두에서 후회(regret)가 가장 작은** 강건한 후보지 조합을 찾는다
- **차별점**: AI가 제시한 가정치(공사 영향 계수 0.7)를 그대로 쓰지 않고 **실시간 교통 데이터로 실측(0.712)** 해 교체, 최적화 1순위가 임야로 드러난 뒤 **전 후보지 산지 필터** 추가

<img src="images/chart_population_vs_warehouse.png" width="560">

### 🛠 Tech Stack
- **Data Collection**: requests, python-dotenv (data.go.kr, KOSIS, 카카오 로컬, VWorld API)
- **Geo Processing**: pyproj (EPSG:5174 → WGS84), haversine 거리
- **Optimization**: PuLP (MILP: MCLP, minimax relative regret)
- **Visualization**: folium, matplotlib

---

## 2. Dataset

| 데이터 | 수집 방법 | 활용 |
|---|---|---|
| 대전 트램 1~14공구 공사구간 | 대전시 트램 사이트 직접 정리 | 시나리오별 서비스 반경 조정 기준 |
| 대전 82개 행정동 인구 | 파일 + 카카오 지오코딩 | MCLP 수요(가중치) |
| 물류창고업 등록정보 (25곳) | data.go.kr API | 기존 시설 위치, 근접 후보 제외 |
| 대전 실시간 교통정보 (도로링크 14,452개) | data.go.kr API | 공사 구간 실측 영향계수 산출 |
| 고속도로 IC 6개소 | 카카오 로컬 API | 후보지별 최단 IC 거리 |
| 개별공시지가 | VWorld API | 최종 후보지 경제성 검토 |
| 폐점 대형부지 2곳 | 언론 보도 확인 | 확정 후보지로 추가 |

> 수집·가공 데이터(`data/`)와 API 키(`.env`)는 저장소에 포함하지 않았습니다. 키를 발급받아 `.env.example`을 참고해 `.env`를 만들면 스크립트로 다시 수집할 수 있습니다.

---

## 3. Project Workflow

### 1. 후보지 생성과 실행 가능성 필터
- 대전 전역 **500m 격자 992개** 생성
- 카카오 역지오코딩으로 **산지(임야) 303개(30.6%) 제외**: 초기 최적화 1순위가 "서구 도마동 산 7"(임야)로 확인된 뒤 추가한 필터
- 기존 물류창고 300m 이내 10개 제외 → 격자 679개 + 폐점부지 2곳 = **최종 후보 681개**

<img src="images/chart_mountain_filter.png" width="520">

### 2. 시나리오 설계
| 시나리오 | 조건 | 서비스 반경 (기본 2km) |
|---|---|---|
| A. 공사 중 | 트램 노선 500m 이내 후보지 | × **0.712** (실측: 영향권 도로 평균 23.46km/h ÷ 대전 전체 32.93km/h) |
| B. 개통 후 | 트램 노선 800m 이내 후보지 | × 1.15 (문헌 기반 가정치, 민감도 분석 대상) |

### 3. 강건 최적화 (Robust MCLP)
- 각 시나리오 단독 최적해 Z_A\*, Z_B\*를 먼저 구함
- 두 시나리오의 상대적 후회 (Z\* − 실제 커버) / Z\* 의 **최댓값을 최소화**하는 MILP를 PuLP로 풀이
- 거점 수 P를 **3 / 5 / 7 / 10**으로 바꿔 민감도 분석, 여러 P에서 공통으로 선택되는 "강건 후보" 식별

<img src="images/chart_p_sensitivity.png" width="560">

### 4. 검증과 시각화
- 최종 후보지의 공시지가, IC 거리 정리
- folium 인터랙티브 지도: [후보지 지도](outputs/candidates_map.html), [인구·창고 격차 지도](outputs/gap_analysis_map.html) (다운로드 후 브라우저로 열기)

<img src="images/infra_vs_population_map.png" width="620">

*회색 = 기존 물류창고, 파란 원 = 행정동 인구, 파랑 = 최종 후보 17곳, 빨간 별 = 강건해 grid_328 (서구 월평동)*

---

## 4. Results

- **P=5 기준**: 시나리오 A만 최적화하면 58.6%, B만 최적화하면 69.9% 인구 커버
- **강건해**: A에서 Z_A\* 대비 **90.5%**, B에서 Z_B\* 대비 **90.6%** 커버 → **최대 상대 후회 9.5%로 억제**
- P를 3~10으로 바꿔도 강건해는 두 시나리오 모두에서 약 90% 커버리지 유지
- **grid_328 (대전 서구 월평동)** 은 P 4개 구간 전체에서 공통 선택. 인구 기준으로는 82개 동 중 32위로, "인구 최다 지역" 직관과 다른 결과

### 한계
- 개통 후 반경 계수(1.15)는 미래 시점이라 실측이 불가능해 문헌 기반 가정치 + 민감도 분석으로 대체
- 산지 필터는 지번 기준 1차 필터이며, 완전한 용도지역 검증은 아님
- 서비스 반경 2km는 라스트마일 거점 가정치 (5km는 대전 전체를 거의 커버해 시나리오 차이가 드러나지 않음)

---

## 5. Repository Structure

```
daejeon-logistics-hub-optimization/
├── src/
│   ├── config.py                    # .env에서 API 키 로드, data/ 경로 설정
│   ├── fetch_traffic.py             # 대전 실시간 교통정보 수집
│   ├── fetch_population.py          # 행정동 인구
│   ├── fetch_warehouse.py           # 물류창고 등록정보 (좌표계 변환)
│   ├── tram_zones.py                # 트램 1~14공구 정보
│   ├── geocode_places.py            # 공구·폐점부지 지오코딩
│   ├── fetch_candidates.py          # 500m 격자 후보지 생성
│   ├── filter_mountain_grid.py      # 산지(임야) 후보 제외
│   ├── filter_warehouse_proximity.py# 기존 창고 300m 이내 제외
│   ├── fetch_ic_distance.py         # 후보지별 최단 IC 거리
│   ├── analyze_traffic_impact.py    # 공사 구간 실측 영향계수(0.712) 산출
│   ├── build_model_inputs.py        # 최적화 입력 통합
│   ├── optimize_location.py         # 강건 MCLP (PuLP)
│   ├── fetch_landprice.py           # 공시지가 조회
│   └── visualize_candidates.py, visualize_gap.py
├── outputs/                         # folium 지도 (html)
├── docs/
│   ├── project_report.html          # 프로젝트 보고서 (웹 페이지)
│   └── references.md                # 참고 문헌
├── images/
├── requirements.txt
└── .env.example
```

### 실행
```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # API 키 입력
python src/fetch_traffic.py   # 이후 위 순서대로 실행
```
