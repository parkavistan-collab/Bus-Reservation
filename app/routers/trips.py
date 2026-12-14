from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Bus, Trip
from app.schemas import TripCreate, TripRead, TripUpdate


router = APIRouter(prefix="/trips", tags=["trips"])


def require_bus(db: Session, bus_id: int) -> None:
    if db.get(Bus, bus_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Bus not found")


@router.post("", response_model=TripRead, status_code=status.HTTP_201_CREATED)
def create_trip(trip: TripCreate, db: Session = Depends(get_db)) -> Trip:
    require_bus(db, trip.bus_id)
    db_trip = Trip(**trip.model_dump())
    db.add(db_trip)
    db.commit()
    db.refresh(db_trip)
    return db_trip


@router.get("", response_model=list[TripRead])
def list_trips(db: Session = Depends(get_db)) -> list[Trip]:
    return list(db.scalars(select(Trip).order_by(Trip.id)))


@router.get("/{trip_id}", response_model=TripRead)
def get_trip(trip_id: int, db: Session = Depends(get_db)) -> Trip:
    trip = db.get(Trip, trip_id)
    if trip is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Trip not found")
    return trip


@router.put("/{trip_id}", response_model=TripRead)
def update_trip(trip_id: int, trip: TripUpdate, db: Session = Depends(get_db)) -> Trip:
    db_trip = db.get(Trip, trip_id)
    if db_trip is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Trip not found")
    require_bus(db, trip.bus_id)

    for field, value in trip.model_dump().items():
        setattr(db_trip, field, value)
    db.commit()
    db.refresh(db_trip)
    return db_trip


@router.delete("/{trip_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_trip(trip_id: int, db: Session = Depends(get_db)) -> Response:
    trip = db.get(Trip, trip_id)
    if trip is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Trip not found")
    db.delete(trip)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
