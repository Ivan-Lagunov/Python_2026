"""Настройка SQLAlchemy и управление сессиями базы данных."""
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./data/app.db")
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

class Base(DeclarativeBase):
    """Базовый класс ORM-моделей."""

def get_db():
    """Предоставляет сессию БД для HTTP-запроса."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
