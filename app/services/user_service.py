from sqlalchemy.orm import Session
from app.models.models import User, Device
from app.schemas.schemas import UserCreate, DeviceCreate


def create_user(db: Session, data: UserCreate) -> User:
    user = User(username=data.username, email=data.email)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def get_user(db: Session, user_id: int) -> User | None:
    return db.query(User).filter(User.id == user_id).first()


def get_users(db: Session) -> list[User]:
    return db.query(User).all()


def create_device(db: Session, data: DeviceCreate) -> Device:
    device = Device(device_id=data.device_id, name=data.name, user_id=data.user_id)
    db.add(device)
    db.commit()
    db.refresh(device)
    return device


def get_device(db: Session, device_id: str) -> Device | None:
    return db.query(Device).filter(Device.device_id == device_id).first()
