"""
API 키를 .env 파일에서 불러오는 설정 모듈.
다른 스크립트에서는 이렇게 씁니다:
    from config import DATA_GO_KR_TRAFFIC_KEY
"""
import os
from pathlib import Path
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(ROOT_DIR / ".env")

DATA_GO_KR_TRAFFIC_KEY = os.getenv("DATA_GO_KR_TRAFFIC_KEY")
DATA_GO_KR_DAEJEON_TRANSPORT_KEY = os.getenv("DATA_GO_KR_DAEJEON_TRANSPORT_KEY")
KOSIS_API_KEY = os.getenv("KOSIS_API_KEY")
KAKAO_REST_API_KEY = os.getenv("KAKAO_REST_API_KEY")
VWORLD_ATTR_API_KEY = os.getenv("VWORLD_ATTR_API_KEY")      # 개별공시지가속성조회
VWORLD_STATUS_API_KEY = os.getenv("VWORLD_STATUS_API_KEY")  # 개별공시지가기본현황조회
DATA_GO_KR_WAREHOUSE_KEY = os.getenv("DATA_GO_KR_WAREHOUSE_KEY")  # 물류창고업등록정보

RAW_DIR = ROOT_DIR / "data" / "raw"
PROCESSED_DIR = ROOT_DIR / "data" / "processed"
RAW_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

if not DATA_GO_KR_TRAFFIC_KEY:
    print("⚠️  DATA_GO_KR_TRAFFIC_KEY가 비어있습니다. .env 파일을 확인하세요.")
