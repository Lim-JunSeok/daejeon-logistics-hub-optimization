"""
'왜 이 자리인가' 근거 시각화.

기존 물류창고(25곳, 대덕구 편중) vs 행정동별 인구(서구 1위) vs
최종 후보지(특히 grid_328, 서구 월평동)를 한 지도에 겹쳐서
"인구는 많은데 기존 인프라가 없는 사각지대"를 보여준다.
"""
import pandas as pd
import folium
from config import PROCESSED_DIR, ROOT_DIR

ROBUST_GRID_ID = 328
DAEJEON_CENTER = [36.35, 127.38]


def load_layers():
    wh = pd.read_csv(PROCESSED_DIR / "warehouse_daejeon.csv")
    pop = pd.read_csv(PROCESSED_DIR / "population_daejeon_dong.csv")

    full = pd.read_csv(PROCESSED_DIR / "final_candidates_full.csv")
    grid = pd.read_csv(PROCESSED_DIR / "grid_candidates_final.csv")
    grid["grid_id"] = range(len(grid))
    cand = full.merge(grid[["grid_id", "grid_lat", "grid_lng"]], on="grid_id", how="left")

    return wh, pop, cand


def build_map(wh: pd.DataFrame, pop: pd.DataFrame, cand: pd.DataFrame) -> folium.Map:
    m = folium.Map(location=DAEJEON_CENTER, zoom_start=12, tiles="CartoDB positron")

    pop_layer = folium.FeatureGroup(name="행정동별 인구 (원 클수록 인구 많음)")
    max_pop = pop["population"].max()
    for _, row in pop.iterrows():
        radius = 4 + 22 * (row["population"] / max_pop)
        folium.CircleMarker(
            location=[row["lat"], row["lng"]],
            radius=radius,
            color="#2b6cb0",
            weight=1,
            fill=True,
            fill_color="#63b3ed",
            fill_opacity=0.35,
            popup=f"{row['gu']} {row['dong']}: {row['population']:,}명",
        ).add_to(pop_layer)
    pop_layer.add_to(m)

    wh_layer = folium.FeatureGroup(name="기존 물류창고 25곳 (대덕구 편중)")
    for _, row in wh.iterrows():
        folium.Marker(
            location=[row["lat"], row["lng"]],
            popup=f"{row['사업장명']}<br>{row['도로명주소']}",
            tooltip=row["사업장명"],
            icon=folium.Icon(color="gray", icon="home"),
        ).add_to(wh_layer)
    wh_layer.add_to(m)

    cand_layer = folium.FeatureGroup(name="최종 후보지 17곳")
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
        ).add_to(cand_layer)
    cand_layer.add_to(m)

    folium.LayerControl(collapsed=False).add_to(m)

    legend_html = """
    <div style="position: fixed; bottom: 30px; left: 30px; z-index: 1000;
                background: white; padding: 10px 14px; border: 1px solid #999;
                border-radius: 6px; font-size: 13px; line-height: 1.6;">
      <b>기존 인프라 vs 인구 vs 최종 후보</b><br>
      <span style="color:#63b3ed">●</span> 인구(동별, 원 클수록 많음)<br>
      <span style="color:gray">●</span> 기존 물류창고 25곳<br>
      <span style="color:red">★</span> 강건해 (서구 월평동)<br>
      <span style="color:blue">●</span> 그 외 최종 후보 16곳
    </div>
    """
    m.get_root().html.add_child(folium.Element(legend_html))

    return m


if __name__ == "__main__":
    wh, pop, cand = load_layers()
    print(f"물류창고 {len(wh)}개, 인구 동 {len(pop)}개, 최종후보 {len(cand)}개 로드")

    m = build_map(wh, pop, cand)
    out_path = ROOT_DIR / "outputs" / "gap_analysis_map.html"
    out_path.parent.mkdir(exist_ok=True)
    m.save(str(out_path))
    print(f"저장 완료: {out_path}")
