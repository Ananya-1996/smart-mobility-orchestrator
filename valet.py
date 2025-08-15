from sqlalchemy.orm import Session
from ..models import ValetRequest
from ..schemas import ValetRequestIn, ValetRequestOut

def create_request(db: Session, data: ValetRequestIn) -> ValetRequestOut:
    req = ValetRequest(plate=data.plate, driver_phone=data.driver_phone, home_address=data.home_address, status="requested")
    db.add(req); db.commit(); db.refresh(req)
    return ValetRequestOut(id=req.id, status=req.status)

def status(db: Session, request_id: int) -> ValetRequestOut:
    req = db.get(ValetRequest, request_id)
    if not req:
        raise ValueError("Not found")
    return ValetRequestOut(id=req.id, status=req.status)

def advance_status(db: Session, request_id: int, new_status: str) -> ValetRequestOut:
    req = db.get(ValetRequest, request_id)
    if not req:
        raise ValueError("Not found")
    req.status = new_status
    db.add(req); db.commit(); db.refresh(req)
    return ValetRequestOut(id=req.id, status=req.status)
