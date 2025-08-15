import math
import random
from typing import List, Tuple
from ..schemas import TrafficPoint, TrafficSnapshot

def _haversine_km(a: Tuple[float, float], b: Tuple[float, float]) -> float:
    R = 6371
    lat1, lon1 = map(math.radians, a)
    lat2, lon2 = map(math.radians, b)
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    x = (math.sin(dlat/2))**2 + math.cos(lat1)*math.cos(lat2)*(math.sin(dlon/2))**2
    return 2*R*math.asin(math.sqrt(x))

def mock_realtime_traffic(center_lat: float, center_lng: float, radius_km: float = 3.0) -> TrafficSnapshot:
    # Simulate ~50 random points with congestion bands
    points: List[TrafficPoint] = []
    for _ in range(50):
        # random offset within radius
        r = radius_km * math.sqrt(random.random())
        theta = random.random() * 2*math.pi
        lat = center_lat + (r/111.0) * math.cos(theta)
        lng = center_lng + (r/(111.0*math.cos(math.radians(center_lat)))) * math.sin(theta)

        # congestion bands (near center busier)
        dist = _haversine_km((center_lat, center_lng), (lat, lng))
        base_cong = max(0, 1.0 - (dist / radius_km))
        congestion = min(1.0, max(0.0, random.gauss(base_cong, 0.15)))
        speed_kph = max(5.0, 60.0 * (1.0 - 0.8*congestion))

        points.append(TrafficPoint(lat=lat, lng=lng, speed_kph=speed_kph, congestion=congestion))

    return TrafficSnapshot(points=points)

# TODO: add real providers (HERE/TomTom/Google Roads). Leave clear method signatures.
def fetch_from_here(*args, **kwargs):
    raise NotImplementedError("Integrate HERE Traffic API (needs API key).")

def fetch_from_tomtom(*args, **kwargs):
    raise NotImplementedError("Integrate TomTom Traffic API (needs API key).")
