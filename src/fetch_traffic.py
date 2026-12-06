"""
대전광역시_대전교통정보 서비스 API 수집.

확인된 실제 스펙 (2026-07-23, Swagger UI 직접 확인):
  Base URL: https://apis.data.go.kr/6300000/rest
  Endpoint: GET /getTrafficInfoAll (전체 도로소통정보 조회)
  파라미터: serviceKey, pageNo, numOfRows (전부 필수)

주의: 이 API는 '현재 시점' 실시간 스냅샷만 제공하고, 과거 특정 날짜를 조회하는
날짜 파라미터가 없음 (원래 계획했던 '공사 전/후 기간별 수집'은 이 API로는 불가능).
따라서 이 데이터는 '트램 공사가 진행 중인 현재' 상태를 대표하는 단일 스냅샷으로 쓰고,
공사중 시나리오의 실측 계수를 만드는 데 사용함 (analyze_traffic_impact.py 참고).
"""
import time
import requests
import pandas as pd
import xml.etree.ElementTree as ET
from config import DATA_GO_KR_DAEJEON_TRANSPORT_KEY, RAW_DIR

BASE_URL = "https://apis.data.go.kr/6300000/rest/getTrafficInfoAll"
PAGE_SIZE = 1000


def fetch_page(page_no: int, num_of_rows: int = PAGE_SIZE) -> tuple[list[dict], int]:
    params = {
        "serviceKey": DATA_GO_KR_DAEJEON_TRANSPORT_KEY,
        "pageNo": page_no,
        "numOfRows": num_of_rows,
    }
    resp = requests.get(BASE_URL, params=params, timeout=15)
    resp.raise_for_status()
    root = ET.fromstring(resp.text)

    total_cnt = int(root.findtext(".//totalCnt", default="0"))
    records = []
    for item in root.findall(".//TRAFFIC"):
        records.append({child.tag: child.text for child in item})
    return records, total_cnt


def fetch_all() -> pd.DataFrame:
    all_records, page = [], 1
    _, total_cnt = fetch_page(1, 1)
    total_pages = (total_cnt + PAGE_SIZE - 1) // PAGE_SIZE
    print(f"전체 {total_cnt}건, {total_pages}페이지 수집 시작")

    while page <= total_pages:
        records, _ = fetch_page(page, PAGE_SIZE)
        all_records.extend(records)
        print(f"  페이지 {page}/{total_pages} ({len(records)}건)")
        page += 1
        time.sleep(0.2)  # 과도한 연속 요청 방지

    df = pd.DataFrame(all_records)
    numeric_cols = ["congestion", "linkLength", "speed", "travelT", "udType", "linkSqc", "linkCount"]
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


if __name__ == "__main__":
    df = fetch_all()
    print(f"\n수집 완료: {len(df)}행")
    print(df.head())

    out_path = RAW_DIR / "traffic_daejeon_current.csv"
    df.to_csv(out_path, index=False, encoding="utf-8-sig")
    print(f"저장 완료: {out_path}")
