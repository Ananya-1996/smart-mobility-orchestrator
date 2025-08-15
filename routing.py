from ..schemas import LatLng, PlanOption, PlanResponse
from .traffic import mock_realtime_traffic
from .parking import nearby, free_slots
from sqlalchemy.orm import Session
import math

def _euclid_km(a: LatLng, b: LatLng) -> float:
    R=6371
    from math import radians, sin, cos, asin, sqrt
    lat1, lon1=(a.lat, a.lng)
    lat2, lon2=(b.lat, b.lng)
    dlat=radians(lat2-lat1); dlon=radians(lon2-lon1)
    x = sin(dlat/2)**2 + cos(radians(lat1))*cos(radians(lat2))*sin(dlon/2)**2
    return 2*R*asin(sqrt(x))

def plan_trip(db: Session, origin: LatLng, destination: LatLng) -> PlanResponse:
    distance_km = _euclid_km(origin, destination)
    traffic = mock_realtime_traffic(origin.lat, origin.lng, radius_km=max(2.0, distance_km))

    avg_cong = sum(p.congestion for p in traffic.points) / max(1, len(traffic.points))

    # Car-only baseline ETA (naive)
    base_speed = 50.0 * (1.0 - 0.6*avg_cong)  # 50kph reduced by congestion
    base_speed = max(8.0, base_speed)
    eta_car = (distance_km / base_speed) * 60.0

    car_only = PlanOption(
        type="car_only",
        summary=f"Drive directly; avg congestion {avg_cong:.2f}",
        eta_minutes=round(eta_car, 1),
        distance_km=round(distance_km, 2),
        cost_estimate=round(distance_km * 8.0, 2)  # fuel/toll rough
    )

    # Park & ride option: find nearest lot with free capacity within 3km of origin
    cand = None
    for lot in nearby(db, origin, max_km=3.0):
        if free_slots(lot) > 2:
            cand = lot
            break

    if cand:
        # Time to lot
        d1 = _euclid_km(origin, LatLng(lat=cand.lat, lng=cand.lng))
        eta_to_lot = max(5.0, (d1 / max(10.0, base_speed)) * 60.0)
        # Ride-hail/metro to destination (assume faster in congestion)
        d2 = _euclid_km(LatLng(lat=cand.lat, lng=cand.lng), destination)
        eta_last_leg = (d2 / 28.0) * 60.0  # assume 28kph mixed-mode
        eta_total = eta_to_lot + 4.0 + eta_last_leg  # add 4 min for parking/transfer

        park_and_ride = PlanOption(
            type="park_and_ride",
            summary=f"Park at {cand.name} then switch to Uber Moto/bike or Metro",
            eta_minutes=round(eta_total, 1),
            distance_km=round(d1 + d2, 2),
            cost_estimate=round((d1*5.0) + (d2*6.0) + 20.0, 2)
        )
    else:
        park_and_ride = PlanOption(
            type="park_and_ride",
            summary="No free nearby parking found; fallback to car-only.",
            eta_minutes=car_only.eta_minutes,
            distance_km=car_only.distance_km,
            cost_estimate=car_only.cost_estimate
        )

    best = park_and_ride if park_and_ride.eta_minutes < car_only.eta_minutes else car_only
    return PlanResponse(best=best, alternatives=[car_only, park_and_ride])
