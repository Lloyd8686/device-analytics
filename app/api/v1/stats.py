from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.schemas import StatCreate, StatOut, TaskResponse, TaskResult
from app.services.stats_service import create_stat, get_stats
from app.services.user_service import get_device
from app.tasks.analysis import analyze_device_stats
from celery.result import AsyncResult

router = APIRouter()


@router.post("/{device_id}", response_model=StatOut)
def post_stat(device_id: str, data: StatCreate, db: Session = Depends(get_db)):
    device = get_device(db, device_id)
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    return create_stat(db, device_id, data)


@router.get("/{device_id}", response_model=list[StatOut])
def list_stats(device_id: str, db: Session = Depends(get_db)):
    device = get_device(db, device_id)
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    return get_stats(db, device_id)


@router.post("/{device_id}/analyze", response_model=TaskResponse)
def trigger_analysis(
    device_id: str,
    start: Optional[str] = None,
    end: Optional[str] = None,
    db: Session = Depends(get_db),
):
    device = get_device(db, device_id)
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    task = analyze_device_stats.delay(device_id, start, end)
    return TaskResponse(task_id=task.id, status="queued")


@router.get("/tasks/{task_id}", response_model=TaskResult)
def get_task_result(task_id: str):
    result = AsyncResult(task_id)
    if result.state == "PENDING":
        return TaskResult(task_id=task_id, status="pending")
    if result.state == "FAILURE":
        return TaskResult(task_id=task_id, status="failed")
    return TaskResult(task_id=task_id, status=result.state.lower(), result=result.result)
