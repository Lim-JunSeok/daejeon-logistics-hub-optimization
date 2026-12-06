"""
카카오 로컬 API로 트램 공구 구간명·폐점부지 지명을 좌표로 일괄 변환.

실행하면 각 지명의 위도/경도를 조회해서 화면에 출력하고,
data/processed/geocoded_places.csv 로 저장합니다.
이후 이 결과를 tram_zones.py / fetch_candidates.py 의 lat/lng에 수동 반영하세요.
"""
import requests
import pandas as pd
from config import KAKAO_REST_API_KEY, PROCESSED_DIR

KEYWORD_SEARCH_URL = "https://dapi.kakao.com/v2/local/search/keyword.json"

# 트램 14공구 구간명에 등장하는 지명 + 폐점부지 2곳
PLACES = [
    "대전광역시 대덕구 연축동",
    "대덕경찰서",
    "한국전력공사 대전세종충남본부",
    "대전 중리네거리",
    "오정농수산물도매시장",
    "대전 수정타운아파트",
    "대전 둔산동 정부청사역",
    "국립중앙과학관",
    "대전 다솔아파트",
    "대전시립박물관",
    "대전공공어린이재활병원",
    "대전 가수원교",
    "대전 관저네거리",
    "대전 진잠네거리",
    "대전서부교육지원청",
    "대전 버드내네거리",
    "대전 보문교",
    "우송대학교",
    "대전광역시 중구 계백로 1700",  # 세이백화점 (폐점이라 상호명 검색 안 됨 -> 주소로 조회)
    "대전광역시 중구 계백로 1690",  # 홈플러스 대전문화점 (폐점이라 상호명 검색 안 됨 -> 주소로 조회)
]


def geocode(query: str):
    headers = {"Authorization": f"KakaoAK {KAKAO_REST_API_KEY}"}
    params = {"query": query}
    resp = requests.get(KEYWORD_SEARCH_URL, headers=headers, params=params, timeout=10)
    resp.raise_for_status()
    docs = resp.json().get("documents", [])
    if not docs:
        return None, None, None
    top = docs[0]
    return top["y"], top["x"], top["place_name"]  # y=위도(lat), x=경도(lng)


def main():
    rows = []
    for place in PLACES:
        lat, lng, matched_name = geocode(place)
        status = "OK" if lat else "NOT FOUND"
        print(f"[{status}] {place:20s} -> {matched_name} ({lat}, {lng})")
        rows.append({"query": place, "matched_name": matched_name, "lat": lat, "lng": lng})

    df = pd.DataFrame(rows)
    out_path = PROCESSED_DIR / "geocoded_places.csv"
    df.to_csv(out_path, index=False, encoding="utf-8-sig")
    print(f"\n저장 완료: {out_path}")


if __name__ == "__main__":
    main()
