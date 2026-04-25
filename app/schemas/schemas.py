from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr


# ── User ──────────────────────────────────────────────────────────────────────

class UserCreate(BaseModel):
    username: str
    email: EmailStr


class UserOut(BaseModel):
    id: int
    username: str
    email: str
    created_at: datetime

    model_config = {"from_attributes": True}


# ── Device ────────────────────────────────────────────────────────────────────

class DeviceCreate(BaseModel):
    device_id: str
    name: Optional[str] = None
    user_id: int


class DeviceOut(BaseModel):
    id: int
    device_id: str
    name: Optional[str]
    user_id: int
    created_at: datetime

    model_config = {"from_attributes": True}


# ── Stats ─────────────────────────────────────────────────────────────────────

class StatCreate(BaseModel):
    x: float
    y: float
    z: float


class StatOut(BaseModel):
    id: int
    device_id: str
    x: float
    y: float
    z: float
    timestamp: datetime

    model_config = {"from_attributes": True}


# ── Analysis ──────────────────────────────────────────────────────────────────

class AxisStats(BaseModel):
    min: Optional[float]
    max: Optional[float]
    count: int
    sum: Optional[float]
    median: Optional[float]


class AnalysisResult(BaseModel):
    device_id: str
    x: AxisStats
    y: AxisStats
    z: AxisStats


class UserAnalysisResult(BaseModel):
    aggregated: AnalysisResult
    per_device: List[AnalysisResult]


class TaskResponse(BaseModel):
    task_id: str
    status: str


class TaskResult(BaseModel):
    task_id: str
    status: str
    result: Optional[AnalysisResult | UserAnalysisResult] = None
