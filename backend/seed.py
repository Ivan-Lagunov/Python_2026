"""Первичное заполнение базы тестовыми пользователями."""
from app.database import Base, engine, SessionLocal
from app.models import User

def seed():
    """Создаёт таблицы и тестовые учётные записи, если их ещё нет."""
    Base.metadata.create_all(bind=engine)
    db=SessionLocal()
    try:
        for username,password in [("student","student123"),("demo","demo123")]:
            if not db.query(User).filter_by(username=username).first():
                db.add(User(username=username,password=password))
        db.commit()
    finally:
        db.close()

if __name__ == "__main__":
    seed()
