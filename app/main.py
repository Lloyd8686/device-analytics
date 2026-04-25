from fastapi import FastAPI
from app.api.v1.router import api_router
from app.db.session import engine
from app.db.base import Base

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Device Stats API",
    description="Система учёта и анализа данных с устройств",
    version="1.0.0",
)

app.include_router(api_router, prefix="/api/v1")


@app.get("/health")
def health_check():
    return {"status": "ok"}
