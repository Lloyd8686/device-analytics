from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.schemas import UserCreate, UserOut, DeviceCreate, DeviceOut, TaskResponse, TaskResult
from app.services.user_service import create_user, get_user, get_users, create_device
from app.tasks.analysis import analyze_user_stats
from celery.result import AsyncResult

router = APIRouter()


@router.post("/", response_model=UserOut)
def register_user(data: UserCreate, db: Session = Depends(get_db)):
    return create_user(db, data)


@router.get("/", response_model=list[UserOut])
def list_users(db: Session = Depends(get_db)):
    return get_users(db)


@router.get("/{user_id}", response_model=UserOut)
def get_user_by_id(user_id: int, db: Session = Depends(get_db)):
    user = get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.post("/{user_id}/devices", response_model=DeviceOut)
def add_device(user_id: int, data: DeviceCreate, db: Session = Depends(get_db)):
    user = get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    data.user_id = user_id
    return create_device(db, data)


@router.post("/{user_id}/analyze", response_model=TaskResponse)
def trigger_user_analysis(
    user_id: int,
    start: Optional[str] = None,
    end: Optional[str] = None,
    db: Session = Depends(get_db),
):
    user = get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    task = analyze_user_stats.delay(user_id, start, end)
    return TaskResponse(task_id=task.id, status="queued")


@router.get("/tasks/{task_id}", response_model=TaskResult)
def get_user_task_result(task_id: str):
    result = AsyncResult(task_id)
    if result.state == "PENDING":
        return TaskResult(task_id=task_id, status="pending")
    if result.state == "FAILURE":
        return TaskResult(task_id=task_id, status="failed")
    return TaskResult(task_id=task_id, status=result.state.lower(), result=result.result)
