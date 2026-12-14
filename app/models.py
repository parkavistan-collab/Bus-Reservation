from datetime import datetime
from decimal import Decimal

from sqlalchemy import DateTime, ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Bus(Base):
    __tablename__ = "buses"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    bus_number: Mapped[str] = mapped_column(String(30), unique=True, index=True)
    operator: Mapped[str] = mapped_column(String(100))
    bus_type: Mapped[str] = mapped_column(String(50))
    capacity: Mapped[int]

    trips: Mapped[list["Trip"]] = relationship(back_populates="bus")


class Trip(Base):
    __tablename__ = "trips"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    bus_id: Mapped[int] = mapped_column(ForeignKey("buses.id", ondelete="RESTRICT"), index=True)
    origin: Mapped[str] = mapped_column(String(100))
    destination: Mapped[str] = mapped_column(String(100))
    departure_time: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    arrival_time: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    fare: Mapped[Decimal] = mapped_column(Numeric(10, 2))

    bus: Mapped[Bus] = relationship(back_populates="trips")
