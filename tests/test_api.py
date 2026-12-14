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


def test_trip_routes_are_not_exposed_on_add_bus_branch(client: TestClient) -> None:
    assert client.get("/trips").status_code == 404
    assert client.post("/trips", json={}).status_code == 404
