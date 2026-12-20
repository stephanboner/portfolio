import pytest

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from portfolio_backend.database import engine, get_db
from portfolio_backend.main import app

@pytest.fixture
def db_session():
    assert engine.url.database == "portfolio_test"

    with Session(engine) as session:
        try:
            yield session
        finally:
            session.rollback()

@pytest.fixture
def api_client(db_session):
    def override_get_db():
        yield db_session
    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as client:
            yield client
    finally:
        app.dependency_overrides.pop(get_db, None)