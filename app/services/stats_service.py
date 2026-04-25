from sqlalchemy.orm import Session
from app.models.models import DeviceStat
from app.schemas.schemas import StatCreate


def create_stat(db: Session, device_id: str, data: StatCreate) -> DeviceStat:
    stat = DeviceStat(device_id=device_id, x=data.x, y=data.y, z=data.z)
    db.add(stat)
    db.commit()
    db.refresh(stat)
    return stat


def get_stats(db: Session, device_id: str) -> list[DeviceStat]:
    return db.query(DeviceStat).filter(DeviceStat.device_id == device_id).all()
