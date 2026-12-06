import os

os.environ["DATABASE_URL"] = "sqlite://"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app


@pytest.fixture
def client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(bind=engine)

    TestingSession = sessionmaker(bind=engine)

    def override_get_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_create_document(client):
    response = client.post(
        "/documents",
        json={
            "number": "TEST-001",
            "title": "Тест құжаты",
            "sender": "Кафедра",
        },
    )

    assert response.status_code == 201
    assert response.json()["number"] == "TEST-001"


def test_list_documents(client):
    client.post(
        "/documents",
        json={
            "number": "TEST-002",
            "title": "Екінші құжат",
            "sender": "Университет",
        },
    )

    response = client.get("/documents")

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_document_not_found(client):
    response = client.get("/documents/999")

    assert response.status_code == 404


def test_update_document_status(client):
    created = client.post(
        "/documents",
        json={
            "number": "TEST-003",
            "title": "Келісу құжаты",
            "sender": "Деканат",
        },
    )

    document_id = created.json()["id"]

    response = client.patch(
        f"/documents/{document_id}/status",
        json={"status": "approved"},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "approved"


def test_add_resolution(client):
    created = client.post(
        "/documents",
        json={
            "number": "TEST-004",
            "title": "Қарар құжаты",
            "sender": "Ректорат",
        },
    )

    document_id = created.json()["id"]

    response = client.post(
        f"/documents/{document_id}/resolutions",
        json={
            "text": "Орындауға жіберілсін",
            "responsible": "Кафедра меңгерушісі",
        },
    )

    assert response.status_code == 201
    assert response.json()["document_id"] == document_id
