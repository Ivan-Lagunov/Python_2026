"""FastAPI-приложение: авторизация, запуск фоновых задач и получение результатов."""
import json, os
from datetime import datetime, timezone
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from .database import Base, engine, get_db, SessionLocal
from .models import User, TaskRun
from .schemas import LoginRequest, LoginResponse, TaskStart
from .auth import issue_token, current_user
from .tasks import TASKS

Base.metadata.create_all(bind=engine)
Path("data/results").mkdir(parents=True, exist_ok=True)
app = FastAPI(title="HW2 Task Backend", version="1.0.0")
pool = ThreadPoolExecutor(max_workers=4)

def execute_run(run_id: int, task_type: str, params: dict):
    """Выполняет задачу в отдельном потоке и сохраняет результат."""
    db = SessionLocal()
    try:
        run = db.get(TaskRun, run_id)
        if not run:
            return
        run.status = "running"
        db.commit()
        try:
            result = TASKS[task_type]["solver"](params)
            output_path = Path("data/results") / f"run_{run_id}.json"
            output_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
            run.result_json = json.dumps(result, ensure_ascii=False)
            run.result_file = str(output_path)
            run.status = "completed"
        except Exception as exc:
            run.status = "failed"
            run.error = str(exc)
        run.finished_at = datetime.now(timezone.utc).replace(tzinfo=None)
        db.commit()
    finally:
        db.close()

@app.get("/health")
def health():
    """Проверка доступности сервиса."""
    return {"status": "ok"}

@app.post("/auth/login", response_model=LoginResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    """Проверяет пользователя и выдаёт токен."""
    user = db.query(User).filter(User.username == payload.username, User.password == payload.password).first()
    if not user:
        raise HTTPException(status_code=401, detail="Неверный логин или пароль")
    token, expires = issue_token(db, user)
    return {"access_token": token, "expires_at": expires.isoformat()}

@app.get("/tasks/types")
def task_types(user=Depends(current_user)):
    """Возвращает доступные типы задач и их схемы."""
    return {name: {k:v for k,v in spec.items() if k != "solver"} for name,spec in TASKS.items()}

@app.post("/tasks")
def start_task(payload: TaskStart, db: Session = Depends(get_db), user=Depends(current_user)):
    """Создаёт запуск и передаёт вычисление в пул фоновых потоков."""
    if payload.task_type not in TASKS:
        raise HTTPException(status_code=404, detail="Неизвестный тип задачи")
    run = TaskRun(user_id=user.id, task_type=payload.task_type,
                  params_json=json.dumps(payload.params, ensure_ascii=False), status="queued")
    db.add(run); db.commit(); db.refresh(run)
    pool.submit(execute_run, run.id, payload.task_type, payload.params)
    return {"run_id": run.id, "status": run.status}

@app.get("/tasks")
def list_tasks(db: Session = Depends(get_db), user=Depends(current_user)):
    """Показывает только запуски текущего пользователя."""
    rows = db.query(TaskRun).filter(TaskRun.user_id == user.id).order_by(TaskRun.id.desc()).all()
    return [{"id":r.id,"task_type":r.task_type,"status":r.status,"created_at":r.created_at.isoformat(),
             "finished_at":r.finished_at.isoformat() if r.finished_at else None,"error":r.error} for r in rows]

@app.get("/tasks/{run_id}")
def get_task(run_id: int, db: Session = Depends(get_db), user=Depends(current_user)):
    """Возвращает статус, результат или ошибку только владельцу запуска."""
    run = db.query(TaskRun).filter(TaskRun.id == run_id, TaskRun.user_id == user.id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Запуск не найден")
    return {"id":run.id,"task_type":run.task_type,"status":run.status,
            "result":json.loads(run.result_json) if run.result_json else None,
            "result_file":run.result_file,"error":run.error}
