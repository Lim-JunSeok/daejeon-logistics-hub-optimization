"""
VWorld API로 개별공시지가 조회.

파이프라인: 지번 주소 -> (주소검색 API) -> PNU(필지고유번호) -> (개별공시지가속성조회 API) -> ㎡당 공시지가

주의: 도로명주소가 아니라 '지번 주소'(동+본번-부번)를 넣어야 함.
      (예: "대전광역시 중구 계백로 1700" X / "대전광역시 중구 문화동 1-16" O)
"""
import requests
from config import VWORLD_ATTR_API_KEY, PROCESSED_DIR
import pandas as pd

ADDRESS_URL = "https://api.vworld.kr/req/address"
LANDPRICE_URL = "https://api.vworld.kr/ned/data/getIndvdLandPriceAttr"


def address_to_pnu(jibun_address: str):
    """지번 주소를 PNU(19자리)로 변환. 주소검색 결과의 level4LC 필드가 PNU."""
    params = {
        "service": "address",
        "request": "getcoord",
        "version": "2.0",
        "crs": "epsg:4326",
        "address": jibun_address,
        "refine": "true",
        "simple": "false",
        "type": "PARCEL",
        "format": "json",
        "key": VWORLD_ATTR_API_KEY,
    }
    resp = requests.get(ADDRESS_URL, params=params, timeout=10)
    resp.raise_for_status()
    data = resp.json()["response"]
    if data["status"] != "OK":
        return None
    return data["refined"]["structure"]["level4LC"]


def get_land_price(pnu: str, stdr_year: str = "2025"):
    """PNU로 개별공시지가(원/㎡) 조회. 가장 최근 갱신된 레코드 하나를 반환."""
    params = {
        "format": "json",
        "key": VWORLD_ATTR_API_KEY,
        "pnu": pnu,
        "stdrYear": stdr_year,
    }
    resp = requests.get(LANDPRICE_URL, params=params, timeout=10)
    resp.raise_for_status()
    body = resp.json().get("indvdLandPrices", {})
    fields = body.get("field", [])
    if not fields:
        return None
    latest = max(fields, key=lambda f: f["lastUpdtDt"])
    return {
        "pnu": pnu,
        "stdr_year": latest["stdrYear"],
        "pblntf_de": latest["pblntfDe"],
        "price_per_sqm": int(latest["pblntfPclnd"]),
    }


def lookup(jibun_address: str, stdr_year: str = "2025"):
    pnu = address_to_pnu(jibun_address)
    if not pnu:
        return {"address": jibun_address, "pnu": None, "price_per_sqm": None}
    price = get_land_price(pnu, stdr_year)
    if not price:
        return {"address": jibun_address, "pnu": pnu, "price_per_sqm": None}
    return {"address": jibun_address, **price}


# 우선 확보한 후보지(폐점부지) 지번 주소
JIBUN_ADDRESSES = [
    "대전광역시 중구 문화동 1-16",  # 세이백화점
    "대전광역시 중구 문화동 1-17",  # 홈플러스 대전문화점
]


if __name__ == "__main__":
    rows = [lookup(addr) for addr in JIBUN_ADDRESSES]
    for r in rows:
        print(r)
    df = pd.DataFrame(rows)
    out_path = PROCESSED_DIR / "landprice_known_sites.csv"
    df.to_csv(out_path, index=False, encoding="utf-8-sig")
    print(f"\n저장 완료: {out_path}")
