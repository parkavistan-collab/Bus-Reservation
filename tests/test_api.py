from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

import app.main as main_module
from app.database import Base, get_db


test_engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestSessionLocal = sessionmaker(bind=test_engine, autoflush=False, expire_on_commit=False)


def override_get_db() -> Generator[Session, None, None]:
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch) -> Generator[TestClient, None, None]:
    Base.metadata.create_all(bind=test_engine)
    monkeypatch.setattr(main_module, "engine", test_engine)
    main_module.app.dependency_overrides[get_db] = override_get_db
    with TestClient(main_module.app) as test_client:
        yield test_client
    main_module.app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)


def test_bus_crud(client: TestClient) -> None:
    bus_response = client.post(
        "/buses",
        json={
            "bus_number": "BUS-101",
            "operator": "City Transit",
            "bus_type": "AC",
            "capacity": 40,
        },
    )
    assert bus_response.status_code == 201
    bus = bus_response.json()

    assert client.get("/buses").json()[0]["id"] == bus["id"]
    assert client.put(
        f"/buses/{bus['id']}",
        json={
            "bus_number": "BUS-101",
            "operator": "City Transit",
            "bus_type": "Sleeper",
            "capacity": 36,
        },
    ).json()["capacity"] == 36

    assert client.delete(f"/buses/{bus['id']}").status_code == 204


def test_trip_crud_and_bus_delete_constraint(client: TestClient) -> None:
    bus_response = client.post(
        "/buses",
        json={
            "bus_number": "BUS-102",
            "operator": "City Transit",
            "bus_type": "AC",
            "capacity": 40,
        },
    )
    bus_id = bus_response.json()["id"]
    trip_response = client.post(
        "/trips",
        json={
            "bus_id": bus_id,
            "origin": "Chennai",
            "destination": "Bengaluru",
            "departure_time": "2026-12-15T08:00:00",
            "arrival_time": "2026-12-15T14:00:00",
            "fare": "25.50",
        },
    )
    assert trip_response.status_code == 201
    trip_id = trip_response.json()["id"]

    assert client.get("/trips").json()[0]["id"] == trip_id
    assert client.get(f"/trips/{trip_id}").status_code == 200
    assert client.delete(f"/buses/{bus_id}").status_code == 409
    assert client.delete(f"/trips/{trip_id}").status_code == 204
    assert client.delete(f"/buses/{bus_id}").status_code == 204


@pytest.mark.parametrize(
    ("origin", "destination", "departure_time", "arrival_time"),
    [
        ("Chennai", "Chennai", "2026-12-15T08:00:00", "2026-12-15T14:00:00"),
        ("Chennai", "Bengaluru", "2026-12-15T14:00:00", "2026-12-15T08:00:00"),
        ("Chennai", "Bengaluru", "2026-12-15T08:00:00+05:30", "2026-12-15T14:00:00"),
    ],
)
def test_trip_rejects_invalid_route_or_times(
    client: TestClient,
    origin: str,
    destination: str,
    departure_time: str,
    arrival_time: str,
) -> None:
    bus_response = client.post(
        "/buses",
        json={
            "bus_number": "BUS-103",
            "operator": "City Transit",
            "bus_type": "AC",
            "capacity": 40,
        },
    )
    response = client.post(
        "/trips",
        json={
            "bus_id": bus_response.json()["id"],
            "origin": origin,
            "destination": destination,
            "departure_time": departure_time,
            "arrival_time": arrival_time,
            "fare": "25.50",
        },
    )
    assert response.status_code == 422
