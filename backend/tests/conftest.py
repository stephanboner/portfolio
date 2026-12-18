import pytest
from sqlalchemy.orm import Session

from portfolio_backend.database import engine


@pytest.fixture
def db_session():
    assert engine.url.database == "portfolio_test"

    with Session(engine) as session:
        try:
            yield session
        finally:
            session.rollback()
