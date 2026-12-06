"""
격자 후보지 992개를 전부 역지오코딩해서 '산'(임야) 지번인 곳을 걸러낸다.
1차 실행가능성 필터 — 완전한 용도지역 검증은 아니지만, 명백히 건축 불가능한
산지 후보를 제거해서 결과 신뢰도를 높임.
"""
import time
import requests
import pandas as pd
from config import KAKAO_REST_API_KEY, PROCESSED_DIR

REVERSE_URL = "https://dapi.kakao.com/v2/local/geo/coord2address.json"


def reverse_geocode(lat: float, lng: float):
    headers = {"Authorization": f"KakaoAK {KAKAO_REST_API_KEY}"}
    resp = requests.get(REVERSE_URL, headers=headers, params={"x": lng, "y": lat}, timeout=10)
    resp.raise_for_status()
    docs = resp.json().get("documents", [])
    if not docs:
        return None, None
    addr = docs[0]["address"]
    return addr["address_name"], addr["mountain_yn"]


if __name__ == "__main__":
    cand = pd.read_csv(PROCESSED_DIR / "grid_candidates.csv")
    print(f"격자 {len(cand)}개 역지오코딩 시작...")

    addresses, mountain_flags = [], []
    for i, row in cand.iterrows():
        addr, myn = reverse_geocode(row["grid_lat"], row["grid_lng"])
        addresses.append(addr)
        mountain_flags.append(myn)
        if (i + 1) % 100 == 0:
            print(f"  {i + 1}/{len(cand)} 처리됨")

    cand["address"] = addresses
    cand["mountain_yn"] = mountain_flags

    n_mountain = (cand["mountain_yn"] == "Y").sum()
    print(f"\n산지(임야) 판정: {n_mountain}개 / {len(cand)}개")

    cand.to_csv(PROCESSED_DIR / "grid_candidates_with_address.csv", index=False, encoding="utf-8-sig")

    filtered = cand[cand["mountain_yn"] != "Y"].reset_index(drop=True)
    filtered.to_csv(PROCESSED_DIR / "grid_candidates_filtered.csv", index=False, encoding="utf-8-sig")
    print(f"필터링 후 {len(filtered)}개 저장 완료: grid_candidates_filtered.csv")
