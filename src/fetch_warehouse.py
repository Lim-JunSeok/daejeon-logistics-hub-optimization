"""
물류창고업체 현황 처리 (기존 물류시설 포화도 파악용).

원본: 행정안전부_기타_물류창고업체 (지방행정인허가데이터), data/raw/warehouse_logistics_raw.csv
     Numbers 앱에서 CSV로 내보낸 대전 지역본 42건.

좌표정보(X,Y)는 위경도가 아니라 EPSG:5174(TM 중부원점, Bessel) 평면좌표라서
pyproj로 위경도(EPSG:4326)로 변환해야 함.
"""
import pandas as pd
from pyproj import Transformer
from config import RAW_DIR, PROCESSED_DIR

SRC_CRS = "EPSG:5174"


def load_warehouses(active_only: bool = True) -> pd.DataFrame:
    df = pd.read_csv(RAW_DIR / "warehouse_logistics_raw.csv")

    if active_only:
        df = df[df["영업상태명"] == "영업/정상"].copy()

    df = df.dropna(subset=["좌표정보(X)", "좌표정보(Y)"]).copy()

    transformer = Transformer.from_crs(SRC_CRS, "EPSG:4326", always_xy=True)
    lngs, lats = transformer.transform(df["좌표정보(X)"].values, df["좌표정보(Y)"].values)
    df["lat"] = lats
    df["lng"] = lngs

    cols = ["사업장명", "도로명주소", "보관장소면적", "일반창고면적", "냉동냉장창고면적",
            "영업상태명", "lat", "lng"]
    return df[cols].reset_index(drop=True)


if __name__ == "__main__":
    df = load_warehouses(active_only=True)
    print(f"영업중인 물류창고 {len(df)}개 (전체 42건 중)")
    print(df.to_string())

    out_path = PROCESSED_DIR / "warehouse_daejeon.csv"
    df.to_csv(out_path, index=False, encoding="utf-8-sig")
    print(f"\n저장 완료: {out_path}")
