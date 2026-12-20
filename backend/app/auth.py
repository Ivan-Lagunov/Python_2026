"""Аутентификация по заранее заданным пользователям и bearer-токенам."""
import secrets
from datetime import datetime, timedelta, timezone
from fastapi import Header, HTTPException, Depends
from sqlalchemy.orm import Session
from .database import get_db
from .models import User, AuthToken

TOKEN_HOURS = 12

def issue_token(db: Session, user: User) -> tuple[str, datetime]:
    """Создаёт случайный токен и сохраняет срок его действия."""
    token = secrets.token_urlsafe(36)
    expires = datetime.now(timezone.utc).replace(tzinfo=None) + timedelta(hours=TOKEN_HOURS)
    db.add(AuthToken(token=token, user_id=user.id, expires_at=expires))
    db.commit()
    return token, expires

def current_user(authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    """Проверяет bearer-токен и возвращает владельца."""
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Требуется Bearer-токен")
    token = authorization.split(" ", 1)[1]
    record = db.query(AuthToken).filter(AuthToken.token == token).first()
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    if not record or record.expires_at < now:
        raise HTTPException(status_code=401, detail="Токен недействителен или истёк")
    user = db.get(User, record.user_id)
    if not user:
        raise HTTPException(status_code=401, detail="Пользователь не найден")
    return user
