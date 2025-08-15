from apscheduler.schedulers.background import BackgroundScheduler
from .db import SessionLocal, engine
from .models import ParkingLot, Base
import random

scheduler = BackgroundScheduler()

def seed_once():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    if not db.query(ParkingLot).first():
        # Add a few demo parking lots
        demo = [
            ("City Center Mall Parking", 12.97194, 77.59369),
            ("Metro Interchange Lot", 12.98264, 77.60522),
            ("Tech Park Multi-level", 12.92802, 77.62711),
        ]
        for name, lat, lng in demo:
            db.add(ParkingLot(name=name, lat=lat, lng=lng, capacity=120, occupied=random.randint(20, 90)))
        db.commit()
    db.close()

def random_occupancy_adjust():
    db = SessionLocal()
    lots = db.query(ParkingLot).all()
    for lot in lots:
        delta = random.randint(-3, 3)
        lot.occupied = max(0, min(lot.capacity, lot.occupied + delta))
        db.add(lot)
    db.commit()
    db.close()

def start():
    seed_once()
    scheduler.add_job(random_occupancy_adjust, "interval", seconds=20, id="occupancy", replace_existing=True)
    scheduler.start()
