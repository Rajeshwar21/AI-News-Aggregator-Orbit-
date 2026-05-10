import httpx
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text

from config import settings
from database import get_db

router = APIRouter()


@router.get("/api/health")
def health_check(db: Session = Depends(get_db)):
    # Check DB
    try:
        db.execute(text("SELECT 1"))
        db_status = "connected"
    except Exception:
        db_status = "error"

    # Check Gemma (non-blocking)
    gemma_status = "reachable"
    try:
        httpx.get(settings.gemma_api_url.replace("/chat", "/models"), timeout=2.0)
    except Exception:
        gemma_status = "unreachable"

    overall = "ok" if db_status == "connected" else "degraded"
    status_code = 200 if overall == "ok" else 503

    from fastapi.responses import JSONResponse
    return JSONResponse(
        status_code=status_code,
        content={"status": overall, "db": db_status, "gemma": gemma_status},
    )
