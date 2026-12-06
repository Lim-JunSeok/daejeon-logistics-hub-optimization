"""
최종 후보지 17곳 시각화 (folium 인터랙티브 지도).

- 17개 후보지를 지도에 표시, 클릭 시 주소/공시지가/IC거리 팝업
- 강건해로 확정된 grid_328(서구 월평동 138)만 별도 색상/아이콘으로 강조
"""
import pandas as pd
import folium
from config import PROCESSED_DIR, ROOT_DIR

ROBUST_GRID_ID = 328  # P=3,5,7,10 전 구간에서 강건해로 선택된 후보

DAEJEON_CENTER = [36.35, 127.38]


def load_final_candidates() -> pd.DataFrame:
    full = pd.read_csv(PROCESSED_DIR / "final_candidates_full.csv")
    grid = pd.read_csv(PROCESSED_DIR / "grid_candidates_final.csv")
    grid["grid_id"] = range(len(grid))

    merged = full.merge(grid[["grid_id", "grid_lat", "grid_lng"]], on="grid_id", how="left")
    return merged


def build_map(cand: pd.DataFrame) -> folium.Map:
    m = folium.Map(location=DAEJEON_CENTER, zoom_start=12, tiles="CartoDB positron")

    for _, row in cand.iterrows():
        is_robust = row["grid_id"] == ROBUST_GRID_ID
        price = row["price_per_sqm"]
        price_txt = f"{price:,.0f}원/㎡" if pd.notna(price) else "가격정보 없음"

        popup_html = f"""
        <b>{row['address']}</b><br>
        공시지가: {price_txt}<br>
        최근접 IC: {row['nearest_ic_name']} ({row['nearest_ic_km']:.2f}km)
        {"<br><b style='color:red'>★ 강건해 (P=3,5,7,10 전 구간 선택)</b>" if is_robust else ""}
        """

        folium.Marker(
            location=[row["grid_lat"], row["grid_lng"]],
            popup=folium.Popup(popup_html, max_width=250),
            tooltip=row["address"],
            icon=folium.Icon(
                color="red" if is_robust else "blue",
                icon="star" if is_robust else "info-sign",
            ),
        ).add_to(m)

    legend_html = """
    <div style="position: fixed; bottom: 30px; left: 30px; z-index: 1000;
                background: white; padding: 10px 14px; border: 1px solid #999;
                border-radius: 6px; font-size: 13px; line-height: 1.6;">
      <b>대전 강건 물류거점 후보지</b><br>
      <span style="color:red">●</span> 강건해 (grid_328, 서구 월평동)<br>
      <span style="color:blue">●</span> 그 외 최종 후보 16곳
    </div>
    """
    m.get_root().html.add_child(folium.Element(legend_html))

    return m


if __name__ == "__main__":
    cand = load_final_candidates()
    print(f"후보지 {len(cand)}개 로드, 좌표 결측 {cand['grid_lat'].isna().sum()}개")

    m = build_map(cand)
    out_path = ROOT_DIR / "outputs" / "candidates_map.html"
    out_path.parent.mkdir(exist_ok=True)
    m.save(str(out_path))
    print(f"저장 완료: {out_path}")
