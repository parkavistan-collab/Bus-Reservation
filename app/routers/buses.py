from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Bus, Trip
from app.schemas import BusCreate, BusRead, BusUpdate


router = APIRouter(prefix="/buses", tags=["buses"])


@router.post("", response_model=BusRead, status_code=status.HTTP_201_CREATED)
def create_bus(bus: BusCreate, db: Session = Depends(get_db)) -> Bus:
    db_bus = Bus(**bus.model_dump())
    db.add(db_bus)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Bus number already exists") from exc
    db.refresh(db_bus)
    return db_bus


@router.get("", response_model=list[BusRead])
def list_buses(db: Session = Depends(get_db)) -> list[Bus]:
    return list(db.scalars(select(Bus).order_by(Bus.id)))


@router.get("/{bus_id}", response_model=BusRead)
def get_bus(bus_id: int, db: Session = Depends(get_db)) -> Bus:
    bus = db.get(Bus, bus_id)
    if bus is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Bus not found")
    return bus


@router.put("/{bus_id}", response_model=BusRead)
def update_bus(bus_id: int, bus: BusUpdate, db: Session = Depends(get_db)) -> Bus:
    db_bus = db.get(Bus, bus_id)
    if db_bus is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Bus not found")

    for field, value in bus.model_dump().items():
        setattr(db_bus, field, value)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Bus number already exists") from exc
    db.refresh(db_bus)
    return db_bus


@router.delete("/{bus_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_bus(bus_id: int, db: Session = Depends(get_db)) -> Response:
    db_bus = db.get(Bus, bus_id)
    if db_bus is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Bus not found")
    if db.scalar(select(Trip.id).where(Trip.bus_id == bus_id).limit(1)) is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot delete a bus that has trips; delete its trips first",
        )

    db.delete(db_bus)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
