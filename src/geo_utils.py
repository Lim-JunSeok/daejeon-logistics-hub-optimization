"""위경도 기반 거리 계산 유틸 (하버사인 + 점-선분 최단거리)."""
from math import radians, sin, cos, sqrt, atan2

# 대전 중심 근처를 기준으로 한 평면 근사 투영 (소규모 지역이라 오차 무시 가능)
ORIGIN_LAT, ORIGIN_LNG = 36.35, 127.38
KM_PER_DEG_LAT = 111.0
KM_PER_DEG_LNG = 111.0 * cos(radians(ORIGIN_LAT))


def haversine_km(lat1, lng1, lat2, lng2) -> float:
    R = 6371.0
    dlat = radians(lat2 - lat1)
    dlng = radians(lng2 - lng1)
    a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlng / 2) ** 2
    return R * 2 * atan2(sqrt(a), sqrt(1 - a))


def to_xy_km(lat, lng):
    """위경도 -> 대전 중심 기준 평면좌표(km). 짧은 거리 계산용 근사."""
    x = (lng - ORIGIN_LNG) * KM_PER_DEG_LNG
    y = (lat - ORIGIN_LAT) * KM_PER_DEG_LAT
    return x, y


def point_to_segment_km(lat, lng, lat1, lng1, lat2, lng2) -> float:
    """점(lat,lng)에서 선분(lat1,lng1)-(lat2,lng2)까지의 최단거리(km)."""
    px, py = to_xy_km(lat, lng)
    ax, ay = to_xy_km(lat1, lng1)
    bx, by = to_xy_km(lat2, lng2)

    abx, aby = bx - ax, by - ay
    ab_len_sq = abx ** 2 + aby ** 2
    if ab_len_sq == 0:
        t = 0.0
    else:
        t = ((px - ax) * abx + (py - ay) * aby) / ab_len_sq
        t = max(0.0, min(1.0, t))

    cx, cy = ax + t * abx, ay + t * aby
    return sqrt((px - cx) ** 2 + (py - cy) ** 2)
