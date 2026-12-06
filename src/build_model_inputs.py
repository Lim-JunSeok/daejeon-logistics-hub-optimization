"""
최적화 모델 입력 데이터 통합.

- 후보지: 격자 992개 + 확정 폐점부지 2개 = 994개
- 수요지: 대전 82개 행정동 (인구 가중치)
- 각 후보지에 '트램 노선까지 최단거리'를 붙여서 공사중/완공후 시나리오 효과 반영 준비
"""
import pandas as pd
from config import PROCESSED_DIR
from tram_zones import TRAM_ZONES
from fetch_candidates import KNOWN_CLOSED_SITES
from geo_utils import point_to_segment_km


def load_candidates() -> pd.DataFrame:
    grid = pd.read_csv(PROCESSED_DIR / "grid_candidates_final.csv")
    grid = grid.rename(columns={"grid_lat": "lat", "grid_lng": "lng"})
    grid["candidate_id"] = ["grid_" + str(i) for i in range(len(grid))]
    grid["name"] = grid["candidate_id"]
    grid["price_per_sqm"] = None

    known = pd.DataFrame(KNOWN_CLOSED_SITES)
    known["candidate_id"] = ["known_" + str(i) for i in range(len(known))]

    cols = ["candidate_id", "name", "lat", "lng", "nearest_ic_km", "nearest_ic_name", "price_per_sqm"]
    cand = pd.concat([grid[cols], known[cols]], ignore_index=True)
    return cand


def load_demand() -> pd.DataFrame:
    return pd.read_csv(PROCESSED_DIR / "population_daejeon_dong.csv")


def add_tram_distance(cand: pd.DataFrame) -> pd.DataFrame:
    """각 후보지에서 14개 공구 선분까지의 최단거리(km)를 계산."""
    cand = cand.copy()
    dists = []
    for _, row in cand.iterrows():
        d = min(
            point_to_segment_km(
                row["lat"], row["lng"],
                z["start_lat"], z["start_lng"], z["end_lat"], z["end_lng"],
            )
            for z in TRAM_ZONES.values()
        )
        dists.append(d)
    cand["tram_dist_km"] = dists
    return cand


if __name__ == "__main__":
    cand = load_candidates()
    print(f"후보지 {len(cand)}개 로드")

    cand = add_tram_distance(cand)
    print("트램 거리 계산 완료")
    print(cand["tram_dist_km"].describe())

    demand = load_demand()
    print(f"\n수요지(동) {len(demand)}개, 총인구 {demand['population'].sum():,}명")

    out_path = PROCESSED_DIR / "model_candidates.csv"
    cand.to_csv(out_path, index=False, encoding="utf-8-sig")
    print(f"\n저장 완료: {out_path}")
