def test_eta_math():
    # Placeholder "unit test" for math expectations
    from backend.app.schemas import LatLng
    from backend.app.routing import plan_trip
    from backend.app.db import SessionLocal, engine
    from backend.app.models import Base

    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    origin = LatLng(lat=12.9719, lng=77.5937)
    dest = LatLng(lat=12.9352, lng=77.6245)
    res = plan_trip(db, origin, dest)
    assert res.best.eta_minutes > 0
    db.close()
