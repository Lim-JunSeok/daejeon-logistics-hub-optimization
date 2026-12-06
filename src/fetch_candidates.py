"""
물류거점 후보지 추출.

방식: 소상공인시장진흥공단 상가(상권)정보(data.go.kr, 15083033)를 분기별로
여러 시점 다운로드한 뒤, "이전 분기엔 있었는데 이번 분기엔 없는" 대형 점포를
찾아 폐점 후보로 간주. 여기에 알려진 폐점(홈플러스·세이백화점)은 수동으로 확정.

이 스크립트는 (1) 알려진 폐점부지 수동 등록 + (2) 격자 기반 유휴부지 후보 생성
두 부분으로 구성됩니다.
"""
import pandas as pd
import numpy as np
from config import RAW_DIR, PROCESSED_DIR

# 1) 알려진 폐점 대형 부지 (뉴스·현장 확인 기반, 위경도는 직접 검색해 채우세요)
KNOWN_CLOSED_SITES = [
    {"name": "홈플러스 대전 문화점", "type": "대형마트_폐점",
     "address": "대전광역시 중구 계백로 1690", "lat": 36.3202926, "lng": 127.4076959,
     "area_sqm": None, "price_per_sqm": 3867000, "nearest_ic_km": 6.17, "nearest_ic_name": "대전IC",
     "note": "2026-02-12 폐점 확정. 공시지가 2025년 기준(fetch_landprice.py). "
             "출처: 다음뉴스 '홈플러스 문화점 결국 폐점' 2026-01-14, "
             "https://v.daum.net/v/20260114173017186"},
    {"name": "세이백화점", "type": "백화점_폐점",
     "address": "대전광역시 중구 계백로 1700", "lat": 36.3206307, "lng": 127.4087991,
     "area_sqm": None, "price_per_sqm": 3564000, "nearest_ic_km": 6.08, "nearest_ic_name": "대전IC",
     "note": "2024-05-19 완전 폐업, 현재 CGV대전점만 영업 중. "
             "홈플러스 문화점과 계백로 상 바로 인접. 공시지가 2025년 기준(fetch_landprice.py). "
             "출처: 한국일보 '결국 문 닫게 된 대전 마지막 향토백화점 세이 가 보니' "
             "https://www.hankookilbo.com/News/Read/A2022060616450003915, "
             "위키백과(백화점세이) https://ko.wikipedia.org/wiki/%EB%B0%B1%ED%99%94%EC%A0%90%EC%84%B8%EC%9D%B4"},
]


def build_grid_candidates(
    lat_min: float, lat_max: float, lng_min: float, lng_max: float, step_m: int = 500
) -> pd.DataFrame:
    """
    대전 시가지 범위를 500m 간격 격자로 나눠 후보지 좌표를 생성.
    이후 소상공인 상가정보와 공간조인(spatial join)해서
    '유휴 공영주차장' 등 조건에 맞는 격자만 남기는 필터링을 추가하세요.
    """
    # 위도 1도 ≈ 111km, 경도 1도 ≈ 111km * cos(위도) — 대전 위도 약 36.35도 기준 근사
    lat_step = step_m / 111_000
    lng_step = step_m / (111_000 * np.cos(np.radians(36.35)))

    lats = np.arange(lat_min, lat_max, lat_step)
    lngs = np.arange(lng_min, lng_max, lng_step)

    grid = [{"grid_lat": la, "grid_lng": ln} for la in lats for ln in lngs]
    df = pd.DataFrame(grid)
    print(f"격자 후보지 {len(df)}개 생성 (간격 {step_m}m)")
    return df


def load_public_parking_lots():
    """TODO: 한국교통안전공단 전국공영주차장정보 API 연동"""
    raise NotImplementedError("공영주차장 API 연동 후 구현하세요")


if __name__ == "__main__":
    # 대전 대략적 시가지 범위 (필요시 더 정밀하게 조정)
    grid_df = build_grid_candidates(
        lat_min=36.28, lat_max=36.42, lng_min=127.30, lng_max=127.47, step_m=500
    )
    out_path = PROCESSED_DIR / "grid_candidates.csv"
    grid_df.to_csv(out_path, index=False, encoding="utf-8-sig")
    print(f"저장 완료: {out_path}")

    known_df = pd.DataFrame(KNOWN_CLOSED_SITES)
    known_df.to_csv(PROCESSED_DIR / "known_closed_sites.csv", index=False, encoding="utf-8-sig")
    print(f"저장 완료: {PROCESSED_DIR / 'known_closed_sites.csv'}")
