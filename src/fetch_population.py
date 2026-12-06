"""
KOSIS/행안부 구별·동별 인구 데이터 처리.

원본: data/raw/구별_동별_세대_및_인구_*.xlsx (동단위 인구, 좌표 없음)
동 이름을 카카오 로컬 API로 지오코딩해서 중심좌표를 붙인 뒤
data/processed/population_daejeon_dong.csv 로 저장.
(격자 후보지의 수요 매칭에 사용 — build_grid_candidates 결과와 결합)
"""
import glob
import requests
import pandas as pd
from config import RAW_DIR, PROCESSED_DIR, KAKAO_REST_API_KEY

KEYWORD_SEARCH_URL = "https://dapi.kakao.com/v2/local/search/keyword.json"


def load_raw_population() -> pd.DataFrame:
    files = glob.glob(str(RAW_DIR / "구별_동별_세대_및_인구*.xlsx"))
    if not files:
        raise FileNotFoundError("data/raw에 '구별_동별_세대_및_인구*.xlsx' 파일이 없습니다.")
    df = pd.read_excel(files[0], header=None)

    df[0] = df[0].ffill()  # 구 이름 forward-fill (동 행에는 비어있음)
    data = df.iloc[3:].copy()
    data = data[data[1] != "소계"]
    data = data.dropna(subset=[1])

    # 컬럼 13 = 가장 최근 분기(2026.1/4) 총인구
    data = data[[0, 1, 13]]
    data.columns = ["gu", "dong", "population"]
    data["population"] = data["population"].astype(int)
    return data.reset_index(drop=True)


def geocode(query: str):
    headers = {"Authorization": f"KakaoAK {KAKAO_REST_API_KEY}"}
    resp = requests.get(KEYWORD_SEARCH_URL, headers=headers, params={"query": query}, timeout=10)
    resp.raise_for_status()
    docs = resp.json().get("documents", [])
    if not docs:
        return None, None
    top = docs[0]
    return float(top["y"]), float(top["x"])


def geocode_dongs(df: pd.DataFrame) -> pd.DataFrame:
    lats, lngs = [], []
    for _, row in df.iterrows():
        lat, lng = geocode(f"대전광역시 {row['gu']} {row['dong']}")
        if lat is None:
            print(f"[경고] 못 찾음: {row['gu']} {row['dong']}")
        lats.append(lat)
        lngs.append(lng)
    df = df.copy()
    df["lat"] = lats
    df["lng"] = lngs
    return df


if __name__ == "__main__":
    raw = load_raw_population()
    print(f"동 {len(raw)}개, 총인구 {raw['population'].sum():,}명")

    geocoded = geocode_dongs(raw)
    missing = geocoded["lat"].isna().sum()
    print(f"지오코딩 실패: {missing}개")

    out_path = PROCESSED_DIR / "population_daejeon_dong.csv"
    geocoded.to_csv(out_path, index=False, encoding="utf-8-sig")
    print(f"저장 완료: {out_path}")
