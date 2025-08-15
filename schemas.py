from pydantic import BaseModel, Field
from typing import Optional, List

class LatLng(BaseModel):
    lat: float
    lng: float

class TrafficPoint(BaseModel):
    lat: float
    lng: float
    speed_kph: float
    congestion: float = Field(ge=0, le=1)

class TrafficSnapshot(BaseModel):
    points: list[TrafficPoint]

class ParkingLotOut(BaseModel):
    id: int
    name: str
    lat: float
    lng: float
    capacity: int
    occupied: int

class PlanRequest(BaseModel):
    origin: LatLng
    destination: LatLng
    prefer_metro: bool = False

class PlanOption(BaseModel):
    type: str   # "car_only" | "park_and_ride"
    summary: str
    eta_minutes: float
    distance_km: float
    cost_estimate: float

class PlanResponse(BaseModel):
    best: PlanOption
    alternatives: list[PlanOption]

class ValetRequestIn(BaseModel):
    plate: str
    driver_phone: str
    home_address: str

class ValetRequestOut(BaseModel):
    id: int
    status: str

class SignalPlanRequest(BaseModel):
    corridor_id: str
    avg_congestion: float  # 0..1
    intersections: List[str]

class SignalPlanOut(BaseModel):
    corridor_id: str
    strategy: str
    splits: dict
