from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, Float, Integer
from .db import Base

class ParkingLot(Base):
    __tablename__ = "parking_lots"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(120))
    lat: Mapped[float] = mapped_column(Float)
    lng: Mapped[float] = mapped_column(Float)
    capacity: Mapped[int] = mapped_column(Integer, default=50)
    occupied: Mapped[int] = mapped_column(Integer, default=0)

class ValetRequest(Base):
    __tablename__ = "valet_requests"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    plate: Mapped[str] = mapped_column(String(20))
    driver_phone: Mapped[str] = mapped_column(String(20))
    home_address: Mapped[str] = mapped_column(String(255))
    status: Mapped[str] = mapped_column(String(20), default="requested")
