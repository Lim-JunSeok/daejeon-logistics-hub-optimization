"""
강건 물류거점 입지 최적화 (Robust Maximum Covering Location Problem).

핵심 아이디어:
  - 후보지 994개 중 P개를 선택해서, 대전 82개 행정동의 인구를
    서비스 반경 R 안에서 최대한 많이 커버하는 게 목표 (MCLP).
  - 트램 노선까지의 거리에 따라 두 시나리오에서 후보지의 '실효 서비스 반경'이 달라짐:
      시나리오 A(공사중, 현재): 트램 노선 500m 이내 후보지는 공사 정체로 실효반경 축소(R*0.7)
      시나리오 B(완공후): 트램 노선 800m 이내 후보지는 환승 연계로 실효반경 확대(R*1.15)
  - 강건 최적화 = 두 시나리오 각각의 최적해 대비 '후회(regret)'가 가장 적은
    후보지 조합 하나를 선택 (minimax relative regret).

용어:
  Z_A*, Z_B* : 시나리오 A, B 각각을 단독으로 최적화했을 때 커버 가능한 최대 인구
  regret     : 강건해가 각 시나리오에서 그 시나리오 최적해 대비 놓치는 인구 비율
"""
import pandas as pd
import pulp
from config import PROCESSED_DIR
from geo_utils import haversine_km

BASE_RADIUS_KM = 2.0  # 라스트마일 물류거점 서비스반경 가정치. 5km는 대전 전체를 거의 다 커버해서
                      # 시나리오간 차이가 안 드러남 (실험으로 확인, 2km가 유의미한 트레이드오프 지점)
CONSTRUCTION_PENALTY_DIST_KM = 0.5   # 이 거리 이내면 공사 정체 영향권
CONSTRUCTION_RADIUS_FACTOR = 0.712   # 실측값 (analyze_traffic_impact.py, 2026-07-23):
                                      # 트램 영향권 도로 평균속도 23.46km/h / 대전시 전체 평균 32.93km/h
COMPLETION_BONUS_DIST_KM = 0.8       # 이 거리 이내면 완공후 환승연계 효과권
COMPLETION_RADIUS_FACTOR = 1.15      # 문헌 기반 가정치 (신분당선 등 사례) — 민감도 분석 대상, 실측 불가(미래 시점)


def effective_radius(tram_dist_km: float, scenario: str) -> float:
    if scenario == "A":  # 공사중
        if tram_dist_km <= CONSTRUCTION_PENALTY_DIST_KM:
            return BASE_RADIUS_KM * CONSTRUCTION_RADIUS_FACTOR
        return BASE_RADIUS_KM
    elif scenario == "B":  # 완공후
        if tram_dist_km <= COMPLETION_BONUS_DIST_KM:
            return BASE_RADIUS_KM * COMPLETION_RADIUS_FACTOR
        return BASE_RADIUS_KM
    raise ValueError(scenario)


def build_coverage(cand: pd.DataFrame, demand: pd.DataFrame, scenario: str) -> dict:
    """demand_idx -> [candidate_idx, ...] 커버 가능한 후보지 목록."""
    coverage = {i: [] for i in demand.index}
    for j, crow in cand.iterrows():
        r = effective_radius(crow["tram_dist_km"], scenario)
        for i, drow in demand.iterrows():
            d = haversine_km(crow["lat"], crow["lng"], drow["lat"], drow["lng"])
            if d <= r:
                coverage[i].append(j)
    return coverage


def solve_mclp(cand, demand, coverage, P, fixed_x=None):
    """
    단일 시나리오 MCLP 풀이. fixed_x가 주어지면(강건해 평가용) 그 해에서의
    커버 인구만 계산(재최적화 없이 값만 구함).
    """
    prob = pulp.LpProblem("MCLP", pulp.LpMaximize)
    x = {j: pulp.LpVariable(f"x_{j}", cat="Binary") for j in cand.index}
    y = {i: pulp.LpVariable(f"y_{i}", cat="Binary") for i in demand.index}

    if fixed_x is not None:
        for j in cand.index:
            prob += x[j] == fixed_x[j]
    else:
        prob += pulp.lpSum(x[j] for j in cand.index) <= P

    for i in demand.index:
        covering = coverage[i]
        if covering:
            prob += y[i] <= pulp.lpSum(x[j] for j in covering)
        else:
            prob += y[i] == 0

    prob += pulp.lpSum(demand.loc[i, "population"] * y[i] for i in demand.index)
    prob.solve(pulp.COIN_CMD(msg=0, path="/opt/homebrew/bin/cbc"))

    covered_pop = pulp.value(prob.objective)
    chosen = [j for j in cand.index if pulp.value(x[j]) > 0.5]
    return covered_pop, chosen, x


def solve_robust(cand, demand, coverage_A, coverage_B, P, Z_A_star, Z_B_star):
    """minimax relative regret: 두 시나리오 각각의 최적 대비 상대적 후회를 최소화."""
    prob = pulp.LpProblem("RobustMCLP", pulp.LpMinimize)
    x = {j: pulp.LpVariable(f"x_{j}", cat="Binary") for j in cand.index}
    yA = {i: pulp.LpVariable(f"yA_{i}", cat="Binary") for i in demand.index}
    yB = {i: pulp.LpVariable(f"yB_{i}", cat="Binary") for i in demand.index}
    t = pulp.LpVariable("max_regret", lowBound=0)

    prob += pulp.lpSum(x[j] for j in cand.index) <= P

    for i in demand.index:
        covA, covB = coverage_A[i], coverage_B[i]
        prob += yA[i] <= (pulp.lpSum(x[j] for j in covA) if covA else 0)
        prob += yB[i] <= (pulp.lpSum(x[j] for j in covB) if covB else 0)

    covered_A = pulp.lpSum(demand.loc[i, "population"] * yA[i] for i in demand.index)
    covered_B = pulp.lpSum(demand.loc[i, "population"] * yB[i] for i in demand.index)

    prob += t >= (Z_A_star - covered_A) / Z_A_star
    prob += t >= (Z_B_star - covered_B) / Z_B_star
    prob += t

    prob.solve(pulp.COIN_CMD(msg=0, path="/opt/homebrew/bin/cbc"))

    chosen = [j for j in cand.index if pulp.value(x[j]) > 0.5]
    covA_val = pulp.value(covered_A)
    covB_val = pulp.value(covered_B)
    return chosen, covA_val, covB_val, pulp.value(t)


def run(P: int = 5, verbose: bool = True):
    cand = pd.read_csv(PROCESSED_DIR / "model_candidates.csv")
    demand = pd.read_csv(PROCESSED_DIR / "population_daejeon_dong.csv")

    coverage_A = build_coverage(cand, demand, "A")
    coverage_B = build_coverage(cand, demand, "B")

    Z_A_star, chosen_A, _ = solve_mclp(cand, demand, coverage_A, P)
    Z_B_star, chosen_B, _ = solve_mclp(cand, demand, coverage_B, P)

    chosen_R, covA_R, covB_R, max_regret = solve_robust(
        cand, demand, coverage_A, coverage_B, P, Z_A_star, Z_B_star
    )

    total_pop = demand["population"].sum()

    if verbose:
        print(f"\n===== P={P} =====")
        print(f"[시나리오 A 단독 최적] 커버인구 {Z_A_star:,.0f} ({Z_A_star/total_pop:.1%}) | 후보: {chosen_A}")
        print(f"[시나리오 B 단독 최적] 커버인구 {Z_B_star:,.0f} ({Z_B_star/total_pop:.1%}) | 후보: {chosen_B}")
        print(f"[강건해(robust)]      A커버 {covA_R:,.0f} ({covA_R/Z_A_star:.1%} of Z_A*), "
              f"B커버 {covB_R:,.0f} ({covB_R/Z_B_star:.1%} of Z_B*)")
        print(f"  최대 상대후회(max regret): {max_regret:.1%}")
        print(f"  선택된 후보지: {[cand.loc[j,'name'] for j in chosen_R]}")

    return {
        "P": P, "Z_A_star": Z_A_star, "Z_B_star": Z_B_star,
        "chosen_A": chosen_A, "chosen_B": chosen_B, "chosen_robust": chosen_R,
        "covA_robust": covA_R, "covB_robust": covB_R, "max_regret": max_regret,
    }


if __name__ == "__main__":
    run(P=5)
