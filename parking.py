from typing import List
from ..schemas import LatLng
from ..models import ParkingLot
from sqlalchemy.orm import Session
import math

def nearby(db: Session, origin: LatLng, max_km: float = 5.0) -> List[ParkingLot]:
    lots = db.query(ParkingLot).all()
    def dist(a, b):
        R=6371
        from math import radians, sin, cos, asin, sqrt
        lat1, lon1=a
        lat2, lon2=b
        dlat=radians(lat2-lat1); dlon=radians(lon2-lon1)
        x = sin(dlat/2)**2 + cos(radians(lat1))*cos(radians(lat2))*sin(dlon/2)**2
        return 2*R*asin(sqrt(x))
    ranked = sorted(lots, key=lambda lot: dist((origin.lat, origin.lng), (lot.lat, lot.lng)))
    return [lot for lot in ranked if dist((origin.lat, origin.lng), (lot.lat, lot.lng)) <= max_km]

def free_slots(lot: ParkingLot) -> int:
    return max(0, lot.capacity - lot.occupied)
