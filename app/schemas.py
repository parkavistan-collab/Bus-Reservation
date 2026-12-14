from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class BusBase(BaseModel):
    bus_number: str = Field(min_length=1, max_length=30)
    operator: str = Field(min_length=1, max_length=100)
    bus_type: str = Field(min_length=1, max_length=50)
    capacity: int = Field(gt=0)


class BusCreate(BusBase):
    pass


class BusUpdate(BusBase):
    pass


class BusRead(BusBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class TripBase(BaseModel):
    bus_id: int = Field(gt=0)
    origin: str = Field(min_length=1, max_length=100)
    destination: str = Field(min_length=1, max_length=100)
    departure_time: datetime
    arrival_time: datetime
    fare: Decimal = Field(ge=0, max_digits=10, decimal_places=2)

    @model_validator(mode="after")
    def validate_route_and_times(self) -> "TripBase":
        if self.origin.strip().casefold() == self.destination.strip().casefold():
            raise ValueError("Origin and destination must be different")
        departure_is_aware = self.departure_time.tzinfo is not None
        arrival_is_aware = self.arrival_time.tzinfo is not None
        if departure_is_aware != arrival_is_aware:
            raise ValueError("Departure and arrival times must both include a timezone or both omit it")
        if self.arrival_time <= self.departure_time:
            raise ValueError("Arrival time must be after departure time")
        return self


class TripCreate(TripBase):
    pass


class TripUpdate(TripBase):
    pass


class TripRead(TripBase):
    id: int

    model_config = ConfigDict(from_attributes=True)
