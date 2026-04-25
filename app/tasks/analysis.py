from typing import Optional
from datetime import datetime
import statistics

from app.tasks.celery_app import celery_app
from app.db.session import SessionLocal
from app.models.models import DeviceStat, Device
from sqlalchemy import func


def _compute_axis(values: list[float]) -> dict:
    if not values:
        return {"min": None, "max": None, "count": 0, "sum": None, "median": None}
    return {
        "min": min(values),
        "max": max(values),
        "count": len(values),
        "sum": sum(values),
        "median": statistics.median(values),
    }


def _build_analysis(device_id: str, rows: list) -> dict:
    xs = [r.x for r in rows]
    ys = [r.y for r in rows]
    zs = [r.z for r in rows]
    return {
        "device_id": device_id,
        "x": _compute_axis(xs),
        "y": _compute_axis(ys),
        "z": _compute_axis(zs),
    }


@celery_app.task(bind=True)
def analyze_device_stats(
    self,
    device_id: str,
    start: Optional[str] = None,
    end: Optional[str] = None,
):
    db = SessionLocal()
    try:
        query = db.query(DeviceStat).filter(DeviceStat.device_id == device_id)
        if start:
            query = query.filter(DeviceStat.timestamp >= datetime.fromisoformat(start))
        if end:
            query = query.filter(DeviceStat.timestamp <= datetime.fromisoformat(end))
        rows = query.all()
        return _build_analysis(device_id, rows)
    finally:
        db.close()


@celery_app.task(bind=True)
def analyze_user_stats(
    self,
    user_id: int,
    start: Optional[str] = None,
    end: Optional[str] = None,
):
    db = SessionLocal()
    try:
        devices = db.query(Device).filter(Device.user_id == user_id).all()
        device_ids = [d.device_id for d in devices]

        per_device = []
        all_rows = []
        for did in device_ids:
            query = db.query(DeviceStat).filter(DeviceStat.device_id == did)
            if start:
                query = query.filter(DeviceStat.timestamp >= datetime.fromisoformat(start))
            if end:
                query = query.filter(DeviceStat.timestamp <= datetime.fromisoformat(end))
            rows = query.all()
            per_device.append(_build_analysis(did, rows))
            all_rows.extend(rows)

        aggregated = _build_analysis(f"user_{user_id}_all", all_rows)

        return {
            "aggregated": aggregated,
            "per_device": per_device,
        }
    finally:
        db.close()
