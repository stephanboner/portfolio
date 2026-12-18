from sqlalchemy import create_engine, URL
from .config import settings

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


database_url = URL.create(
    drivername="postgresql+psycopg",
    username=settings.POSTGRES_USER,
    password=settings.POSTGRES_PASSWORD,
    host=settings.POSTGRES_HOST,
    port=settings.POSTGRES_PORT,
    database=settings.POSTGRES_DB
)

engine = create_engine(database_url, echo=False)
