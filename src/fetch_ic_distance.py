"""
대전 주요 고속도로 IC 좌표 확보 + 후보지별 최단 IC거리 계산.

물류센터 입지선정 문헌에서 "근접 IC거리"가 핵심 변수로 꼽혀서 추가.
IC 좌표는 카카오 로컬 API로 지오코딩(geocode_places.py와 동일 방식).
"""
import requests
import numpy as np
import pandas as pd
from math import radians, sin, cos, sqrt, atan2
from config import KAKAO_REST_API_KEY, PROCESSED_DIR

KEYWORD_SEARCH_URL = "https://dapi.kakao.com/v2/local/search/keyword.json"

# 대전 시가지를 감싸는 주요 고속도로 IC
DAEJEON_IC_NAMES = [
    "유성IC",
    "대전IC",
    "신탄진IC",
    "서대전IC",
    "북대전IC",
    "남대전IC",
]


def geocode(query: str):
    headers = {"Authorization": f"KakaoAK {KAKAO_REST_API_KEY}"}
    resp = requests.get(KEYWORD_SEARCH_URL, headers=headers, params={"query": query}, timeout=10)
    resp.raise_for_status()
    docs = resp.json().get("documents", [])
    if not docs:
        return None
    d = docs[0]
    return float(d["y"]), float(d["x"]), d["place_name"]


def get_ic_coords() -> pd.DataFrame:
    rows = []
    for name in DAEJEON_IC_NAMES:
        result = geocode(f"대전 {name}")
        if result:
            lat, lng, matched = result
            rows.append({"ic_name": name, "matched_name": matched, "lat": lat, "lng": lng})
        else:
            print(f"[경고] {name} 못 찾음")
    return pd.DataFrame(rows)


def haversine(lat1, lng1, lat2, lng2):
    R = 6371  # km
    dlat = radians(lat2 - lat1)
    dlng = radians(lng2 - lng1)
    a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlng / 2) ** 2
    return R * 2 * atan2(sqrt(a), sqrt(1 - a))


def nearest_ic_distance(lat: float, lng: float, ic_df: pd.DataFrame):
    """주어진 좌표에서 가장 가까운 IC까지의 거리(km)와 IC 이름을 반환."""
    dists = ic_df.apply(lambda r: haversine(lat, lng, r["lat"], r["lng"]), axis=1)
    idx = dists.idxmin()
    return dists[idx], ic_df.loc[idx, "ic_name"]


if __name__ == "__main__":
    ic_df = get_ic_coords()
    print("=== 대전 주요 IC 좌표 ===")
    print(ic_df.to_string())

    out_path = PROCESSED_DIR / "daejeon_ic_coords.csv"
    ic_df.to_csv(out_path, index=False, encoding="utf-8-sig")
    print(f"\n저장 완료: {out_path}")

    # 격자 후보지에 최단 IC거리 컬럼 추가
    grid_path = PROCESSED_DIR / "grid_candidates.csv"
    grid_df = pd.read_csv(grid_path)
    results = grid_df.apply(
        lambda r: nearest_ic_distance(r["grid_lat"], r["grid_lng"], ic_df), axis=1
    )
    grid_df["nearest_ic_km"] = results.apply(lambda x: x[0])
    grid_df["nearest_ic_name"] = results.apply(lambda x: x[1])

    grid_df.to_csv(grid_path, index=False, encoding="utf-8-sig")
    print(f"\n격자 후보지에 IC거리 반영 완료: {grid_path}")
    print(grid_df.describe()[["nearest_ic_km"]])
