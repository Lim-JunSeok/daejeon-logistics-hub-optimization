# 참고문헌 목록 (검증됨)

2026-07-24 WebSearch로 실제 검색·확인한 문헌만 기록. 저자/연도가 검색 스니펫에서
확인 안 된 항목은 "확인필요"로 표시 — 보고서에 인용하기 전에 링크 열어서
정확한 서지정보(저자/연도/발행처)를 직접 확인할 것.

---

## 1. 물류센터/물류거점 입지선정 결정요인
→ 우리 모델의 "근접IC거리"를 설명변수로 채택한 근거

1. 김세영, 「풀필먼트 센터 입지선정 요인의 중요도 연구」, 인천대학교
   https://www.dbpia.co.kr/journal/detail?nodeId=T15939443
   - AHP 복합가중치 분석: IC 인접성 0.085, 시장접근성 0.251, 인력수급 0.209
   - **가장 직접적으로 쓸 수 있는 근거**: "IC거리가 실제로 물류센터 입지선정의
     정량적 평가요인으로 쓰인다"는 걸 가중치 수치로 뒷받침함

2. 「물류창고 입지 결정요인에 관한 연구」(확인필요: 저자/연도)
   http://www.reacademy.org/rboard/data/krea2_new/67_6.pdf

3. 「수도권 물류센터 매출액과 입지결정요인에 관한 연구」(확인필요: 저자/연도)
   https://scienceon.kisti.re.kr/srch/selectPORSrchArticle.do?cn=DIKO0013852563&dbt=DIKO
   - 임대료·주타입·주차대수·연면적·용도지역·근접IC거리·서울거리 등 10개 항목을
     입지결정요인으로 제시

4. 「도심형 물류센터 입주자의 입지선정 영향요인에 관한 연구」(확인필요: 저자/연도)
   https://scienceon.kisti.re.kr/srch/selectPORSrchArticle.do?cn=DIKO0012126883&dbt=DIKO

5. 「지역물류단지 최적 입지선정을 위한 방법론 연구」(확인필요: 저자/연도)
   https://www.kci.go.kr/kciportal/landing/article.kci?arti_id=ART002308669

---

## 2. 도시철도 개통이 지역/상권/부동산에 미치는 영향
→ 우리 모델의 "완공후 보너스 계수(1.15)" 가정 근거

1. 서울연구원 (2012), 「신분당선 개통에 따른 영향 분석 및 대응방안 연구」
   - 검색 스니펫에서 발행연도(2012)·발행기관(서울연구원) 확인됨
   - 공식 연구보고서라 신뢰도 높음. 원문 링크는 서울연구원 홈페이지에서 재검색 필요

2. 「수도권 신도시 내 도시철도 개통에 따른 주택가격 변화」, 한국부동산분석학회
   https://www.ejrea.org/archive/view_article?pid=jrea-8-1-109
   - vol.8 no.1 (확인필요: 정확한 발행연도·저자)

⚠️ 신분당선/광주1호선 관련해서 "완공 후 서비스반경이 15~25% 확대된다"는
**정량적 수치 자체를 직접 제시하는 논문은 아직 못 찾음.** 지금 문헌들은
"영향이 있다"는 정성적 근거이지, 1.15라는 계수를 직접 뒷받침하진 않음.
→ 이 부분은 여전히 "문헌이 방향성은 지지하나 정확한 계수는 가정치"라고
보고서에 정직하게 적어야 함 (기존에 합의한 민감도분석 1.05~1.25로 방어).

---

## 3. Robust Facility Location / Minimax Regret 방법론
→ 우리 강건최적화 모델 구조 자체의 학술적 근거

1. 「The scenario based regret and Min-max regret approach for
   location-allocation model of distribution center, with uncertain parameters」
   https://www.researchgate.net/publication/261523738
   - **가장 직접적으로 일치하는 논문**: 물류센터(distribution center)
     입지-할당 문제에 시나리오 기반 min-max regret을 적용한 사례.
     우리 모델과 문제 구조가 거의 동일함

2. 「A minimax regret model for the leader–follower facility location problem」,
   Annals of Operations Research (Springer), DOI: 10.1007/s10479-020-03826-y
   https://link.springer.com/article/10.1007/s10479-020-03826-y

3. 「Hub Location under Uncertainty: a Minimax Regret Model for the
   Capacitated Problem with Multiple Allocations」(arXiv, 2015)
   https://arxiv.org/pdf/1503.05960

4. 「Stochastic p-Robust Location Problems」
   https://optimization-online.org/wp-content/uploads/2004/08/921.pdf
   - relative regret 제약을 쓰는 p-robust 접근 — 우리가 쓴 "상대적 후회(regret)"
     개념과 동일한 계열

---

## 다음 할 일
- "확인필요" 표시된 항목들은 링크 열어서 저자/연도 직접 확인 후 갱신
- 특히 1번(김세영, IC 인접성 가중치 0.085)과 3-1번(distribution center min-max regret)
  두 개는 우리 모델의 핵심 설계를 직접 뒷받침하는 논문이라 보고서 인용 우선순위로
- 2번(신분당선 영향)은 "정성적 방향성"만 지지, 계수(1.15) 자체의 직접 근거는 아님 —
  보고서에 과장해서 인용하지 말 것
