from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from .deps import get_db_dep
from .services.traffic import mock_realtime_traffic
from .services.parking import nearby
from .services.routing import plan_trip
from .services.valet import create_request, status, advance_status
from .schemas import LatLng, PlanRequest, ValetRequestIn, SignalPlanRequest, SignalPlanOut
from .tasks import start as start_tasks
from .db import Base, engine
from fastapi.staticfiles import StaticFiles
from pathlib import Path

app = FastAPI(title="Smart Mobility Orchestrator", version="0.1.0")

# DB init
Base.metadata.create_all(bind=engine)

# Background tasks
start_tasks()

# Static frontend
static_dir = Path(__file__).resolve().parents[2] / "frontend" / "static"
app.mount("/", StaticFiles(directory=str(static_dir), html=True), name="static")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/traffic/snapshot")
def traffic_snapshot(lat: float = Query(...), lng: float = Query(...), radius_km: float = 3.0):
    return mock_realtime_traffic(lat, lng, radius_km)

@app.get("/parking/nearby")
def parking_nearby(lat: float, lng: float, db: Session = Depends(get_db_dep)):
    origin = LatLng(lat=lat, lng=lng)
    lots = nearby(db, origin)
    return [
        {"id": lot.id, "name": lot.name, "lat": lot.lat, "lng": lot.lng, "capacity": lot.capacity, "occupied": lot.occupied}
        for lot in lots
    ]

@app.post("/plan")
def plan(req: PlanRequest, db: Session = Depends(get_db_dep)):
    return plan_trip(db, req.origin, req.destination)

@app.post("/valet/request")
def valet_request(data: ValetRequestIn, db: Session = Depends(get_db_dep)):
    return create_request(db, data)

@app.get("/valet/status/{request_id}")
def valet_status(request_id: int, db: Session = Depends(get_db_dep)):
    try:
        return status(db, request_id)
    except ValueError:
        raise HTTPException(status_code=404, detail="Not found")

@app.post("/valet/advance/{request_id}")
def valet_advance(request_id: int, new_status: str, db: Session = Depends(get_db_dep)):
    try:
        return advance_status(db, request_id, new_status)
    except ValueError:
        raise HTTPException(status_code=404, detail="Not found")

@app.post("/control/signal-plan", response_model=SignalPlanOut)
def control_signal_plan(req: SignalPlanRequest):
    # Toy adaptive split: allocate green proportionally inverse to congestion
    base = max(0.1, 1.0 - req.avg_congestion)
    splits = {ix: round(base / max(1, len(req.intersections)), 2) for ix in req.intersections}
    return SignalPlanOut(
        corridor_id=req.corridor_id,
        strategy="proportional_greens_v1",
        splits=splits
    )
