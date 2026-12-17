import os
import importlib

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

os.environ.setdefault("DB_ADDR", "localhost")
os.environ.setdefault("DB_USER", "test")
os.environ.setdefault("DB_PASSWORD", "test")
os.environ.setdefault("DB_NAME", "test")

from user_backend.__main__ import app
from user_backend.models.base import Base

user_router = importlib.import_module("user_backend.routers.user")


@pytest.fixture
def client(tmp_path, monkeypatch):
    engine = create_engine(f"sqlite:///{tmp_path / 'test.db'}")
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine)

    class TestDatabase:
        def __enter__(self):
            self.session = session_factory()
            return self.session

        def __exit__(self, exc_type, exc_val, exc_tb):
            if exc_type:
                self.session.rollback()
            else:
                self.session.commit()
            self.session.close()

    monkeypatch.setattr(user_router, "Database", TestDatabase)

    with TestClient(app) as test_client:
        yield test_client

    engine.dispose()


def test_create_user(client):
    response = client.post(
        "/api/v1/users/",
        json={"name": "Ivan", "age": 20, "male": True}
    )

    assert response.status_code == 201
    assert isinstance(response.json(), int)


def test_get_user(client):
    created = client.post(
        "/api/v1/users/",
        json={"name": "Anna", "age": 22, "male": False}
    )

    user_id = created.json()
    response = client.get(f"/api/v1/users/{user_id}")

    assert response.status_code == 200
    assert response.json()["name"] == "Anna"
    assert response.json()["male"] is False


def test_get_nonexistent_user(client):
    response = client.get("/api/v1/users/999")

    assert response.status_code == 404
    assert response.json() == {"detail": "User not found"}


def test_get_users(client):
    created = client.post(
        "/api/v1/users/",
        json={"name": "Petr", "age": 25, "male": True}
    )

    assert created.status_code == 201

    response = client.get("/api/v1/users/")

    assert response.status_code == 200
    assert any(user["name"] == "Petr" for user in response.json())
