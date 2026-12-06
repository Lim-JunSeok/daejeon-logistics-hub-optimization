"""
산지 필터링된 격자 후보지에서, 기존 물류창고 300m 이내 후보를 추가로 제외.
'이미 포화된 곳 재추천' 문제를 막는 강건성 필터 (경쟁도 반영).
"""
import pandas as pd
from config import PROCESSED_DIR
from geo_utils import haversine_km

EXCLUSION_RADIUS_KM = 0.3


def nearest_warehouse_km(lat, lng, wh_df):
    dists = wh_df.apply(lambda r: haversine_km(lat, lng, r["lat"], r["lng"]), axis=1)
    return dists.min()


if __name__ == "__main__":
    cand = pd.read_csv(PROCESSED_DIR / "grid_candidates_filtered.csv")
    wh = pd.read_csv(PROCESSED_DIR / "warehouse_daejeon.csv")

    print(f"산지필터링 후 후보지 {len(cand)}개, 기존 물류창고 {len(wh)}개")

    cand["nearest_warehouse_km"] = cand.apply(
        lambda r: nearest_warehouse_km(r["grid_lat"], r["grid_lng"], wh), axis=1
    )

    n_excluded = (cand["nearest_warehouse_km"] < EXCLUSION_RADIUS_KM).sum()
    print(f"기존 창고 {EXCLUSION_RADIUS_KM*1000:.0f}m 이내라 제외: {n_excluded}개")

    filtered = cand[cand["nearest_warehouse_km"] >= EXCLUSION_RADIUS_KM].reset_index(drop=True)
    filtered.to_csv(PROCESSED_DIR / "grid_candidates_final.csv", index=False, encoding="utf-8-sig")
    print(f"최종 후보지 {len(filtered)}개 저장 완료: grid_candidates_final.csv")
