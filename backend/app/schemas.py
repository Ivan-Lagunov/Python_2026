"""Pydantic-схемы входных параметров и ответов API."""
from pydantic import BaseModel, Field
from typing import Any

class LoginRequest(BaseModel):
    """Данные входа."""
    username: str
    password: str

class LoginResponse(BaseModel):
    """Выданный токен."""
    access_token: str
    token_type: str = "bearer"
    expires_at: str

class TaskStart(BaseModel):
    """Запрос запуска задачи."""
    task_type: str
    params: dict[str, Any] = Field(default_factory=dict)

class TaskInfo(BaseModel):
    """Сведения о запуске."""
    id: int
    task_type: str
    status: str
    created_at: str
    finished_at: str | None = None
    error: str | None = None

class BusyParams(BaseModel):
    """Параметры задачи бесполезных вычислений."""
    seconds: float = Field(default=5, ge=0.1, le=300)

class PrimesParams(BaseModel):
    """Параметры поиска простых чисел."""
    limit: int = Field(default=300000, ge=10, le=3000000)

class BusyResult(BaseModel):
    """Результат задачи бесполезных вычислений."""
    requested_seconds: float
    actual_seconds: float
    iterations: int
    checksum: float

class PrimesResult(BaseModel):
    """Результат поиска простых чисел."""
    limit: int
    prime_count: int
    largest_prime: int | None
    iterations: int
    actual_seconds: float