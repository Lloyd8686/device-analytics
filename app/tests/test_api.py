import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.db.base import Base
from app.db.session import get_db

SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_create_user():
    r = client.post("/api/v1/users/", json={"username": "alice", "email": "alice@example.com"})
    assert r.status_code == 200
    data = r.json()
    assert data["username"] == "alice"


def test_add_device():
    # create user first
    u = client.post("/api/v1/users/", json={"username": "bob", "email": "bob@example.com"}).json()
    r = client.post(
        f"/api/v1/users/{u['id']}/devices",
        json={"device_id": "dev-001", "name": "Sensor 1", "user_id": u["id"]},
    )
    assert r.status_code == 200
    assert r.json()["device_id"] == "dev-001"


def test_post_stat():
    u = client.post("/api/v1/users/", json={"username": "carol", "email": "carol@example.com"}).json()
    client.post(
        f"/api/v1/users/{u['id']}/devices",
        json={"device_id": "dev-002", "name": "Sensor 2", "user_id": u["id"]},
    )
    r = client.post("/api/v1/stats/dev-002", json={"x": 1.0, "y": 2.0, "z": 3.0})
    assert r.status_code == 200
    assert r.json()["x"] == 1.0


def test_list_stats():
    r = client.get("/api/v1/stats/dev-002")
    assert r.status_code == 200
    assert isinstance(r.json(), list)


def test_device_not_found():
    r = client.post("/api/v1/stats/nonexistent", json={"x": 1.0, "y": 2.0, "z": 3.0})
    assert r.status_code == 404
