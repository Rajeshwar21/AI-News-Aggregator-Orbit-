import math
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from database import get_db
from models.feed_item import FeedItem
from models.source import Source
from services.pipeline import run_scrape_pipeline
from config import settings

router = APIRouter()


# ── Response schemas ──────────────────────────────────────────────────────────

class FeedItemResponse(BaseModel):
    id: int
    title: str
    url: str
    summary: Optional[str]
    category: str
    source_name: str
    published_at: Optional[datetime]
    scraped_at: datetime
    user_rating: Optional[str] = None


class FeedResponse(BaseModel):
    items: list[FeedItemResponse]
    total: int
    page: int
    limit: int
    pages: int


class ScrapeResponse(BaseModel):
    scraped: int
    new: int
    stored: int


# ── Endpoints ─────────────────────────────────────────────────────────────────

@router.get("/api/feed", response_model=FeedResponse)
def get_feed(
    source: Optional[str] = Query(None, description="Comma-separated category filter"),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=50),
    db: Session = Depends(get_db),
):
    base = select(FeedItem).join(Source, FeedItem.source_id == Source.id)
    count_stmt = select(func.count(FeedItem.id)).join(Source, FeedItem.source_id == Source.id)

    if source:
        categories = [s.strip() for s in source.split(",")]
        base = base.where(FeedItem.category.in_(categories))
        count_stmt = count_stmt.where(FeedItem.category.in_(categories))

    total = db.execute(count_stmt).scalar() or 0
    items = db.execute(
        base.order_by(FeedItem.scraped_at.desc())
        .offset((page - 1) * limit)
        .limit(limit)
    ).scalars().all()

    return FeedResponse(
        items=[
            FeedItemResponse(
                id=item.id,
                title=item.title,
                url=item.url,
                summary=item.summary,
                category=item.category,
                source_name=item.source.name,
                published_at=item.published_at,
                scraped_at=item.scraped_at,
            )
            for item in items
        ],
        total=total,
        page=page,
        limit=limit,
        pages=max(1, math.ceil(total / limit)) if total > 0 else 1,
    )


@router.post("/api/scrape", response_model=ScrapeResponse)
def trigger_scrape(db: Session = Depends(get_db)):
    result = run_scrape_pipeline(db, limit=10)
    return ScrapeResponse(**result)
