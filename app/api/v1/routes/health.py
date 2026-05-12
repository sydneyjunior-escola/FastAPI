import time
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.database import get_db

router = APIRouter(tags=["health"])


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


class DatabaseHealthResponse(BaseModel):
    status: Literal["healthy"] = "healthy"
    connected: bool = True
    latency_ms: float = Field(description="Tempo até o SELECT 1 concluir")
    dialect: str = Field(description="Nome do dialeto SQLAlchemy (ex.: sqlite, postgresql)")
    server_version: str | None = Field(
        default=None,
        description="Versão reportada pelo servidor, quando disponível",
    )


@router.get("/health/db", response_model=DatabaseHealthResponse)
def database_health(db: Session = Depends(get_db)) -> DatabaseHealthResponse:
    dialect_name = db.get_bind().dialect.name
    t0 = time.perf_counter()
    try:
        db.execute(text("SELECT 1")).scalar_one()
    except SQLAlchemyError as exc:
        raise HTTPException(
            status_code=503,
            detail=f"Banco indisponível: {str(exc)}",
        ) from exc
    latency_ms = round((time.perf_counter() - t0) * 1000, 2)

    server_version: str | None = None
    try:
        if dialect_name == "postgresql":
            row = db.execute(text("SELECT version()")).scalar_one()
            server_version = str(row).split("\n")[0].strip() if row else None
        elif dialect_name == "sqlite":
            server_version = str(db.execute(text("SELECT sqlite_version()")).scalar_one())
        elif dialect_name in ("mysql", "mariadb"):
            row = db.execute(text("SELECT VERSION()")).scalar_one()
            server_version = str(row) if row is not None else None
    except SQLAlchemyError:
        server_version = None

    return DatabaseHealthResponse(
        latency_ms=latency_ms,
        dialect=dialect_name,
        server_version=server_version,
    )
