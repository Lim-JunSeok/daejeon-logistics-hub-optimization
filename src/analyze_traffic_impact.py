"""
트램 통제구간 명칭과 실시간 교통정보 노드명을 매칭해서,
'공사중 시나리오'의 실효반경 축소 계수를 실측치로 산출.

방법:
  1. tram_zones.py의 구간명/통제구간에 등장하는 실제 교차로·지명 키워드 목록을 만든다.
  2. traffic_daejeon_current.csv의 startNodeName/endNodeName에 그 키워드가 포함된 링크를
     '트램 영향권 도로'로 분류한다.
  3. 영향권 도로 평균속도 / 대전시 전체 평균속도 = 실측 계수.
"""
import pandas as pd
from config import RAW_DIR

# 트램 14개 공구의 구간명 + 공식 통제구간에 등장한 실제 지명 키워드
TRAM_KEYWORDS = [
    "연축", "대덕경찰서", "한전", "중리네거리", "오정농수산물",
    "수정타운", "정부청사", "국립중앙과학관", "다솔", "대전시립박물관",
    "어린이재활병원", "가수원교", "관저네거리", "진잠네거리",
    "서부교육지원청", "버드내네거리", "보문교", "우송대",
    "선사유적네거리", "한밭대로네거리", "대덕대교네거리",
    "구성삼거리", "카이스트교삼거리", "유성네거리", "도안5단지네거리",
    "상대지하차도", "정림삼거리", "도마삼거리", "죽전네거리",
    "신안네거리", "대전역", "보람아파트네거리", "동부여성가족원",
]


def match_affected_links(df: pd.DataFrame) -> pd.DataFrame:
    pattern = "|".join(TRAM_KEYWORDS)
    mask = (
        df["startNodeName"].astype(str).str.contains(pattern, na=False)
        | df["endNodeName"].astype(str).str.contains(pattern, na=False)
    )
    return df[mask]


if __name__ == "__main__":
    df = pd.read_csv(RAW_DIR / "traffic_daejeon_current.csv")
    df = df.dropna(subset=["speed"])
    df = df[df["speed"] > 0]

    affected = match_affected_links(df)

    city_avg_speed = df["speed"].mean()
    affected_avg_speed = affected["speed"].mean()
    ratio = affected_avg_speed / city_avg_speed

    print(f"전체 도로 링크: {len(df)}개, 평균속도 {city_avg_speed:.2f} km/h")
    print(f"트램 영향권 매칭 링크: {len(affected)}개, 평균속도 {affected_avg_speed:.2f} km/h")
    print(f"\n실측 공사중 계수 = {affected_avg_speed:.2f} / {city_avg_speed:.2f} = {ratio:.3f}")

    print("\n=== 매칭된 도로 샘플 (상위 15개) ===")
    print(affected[["roadName", "startNodeName", "endNodeName", "speed", "congestion"]].head(15).to_string())

    print("\n=== 키워드별 매칭 건수 ===")
    for kw in TRAM_KEYWORDS:
        cnt = (
            df["startNodeName"].astype(str).str.contains(kw, na=False)
            | df["endNodeName"].astype(str).str.contains(kw, na=False)
        ).sum()
        if cnt > 0:
            print(f"  {kw}: {cnt}건")
