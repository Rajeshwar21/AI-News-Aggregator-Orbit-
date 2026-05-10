from sqlalchemy.orm import Session
from models.feed_item import FeedItem
from scrapers.base import ScrapedItem


def is_duplicate(url: str, db: Session) -> bool:
    return db.query(FeedItem).filter(FeedItem.url == url).first() is not None


def filter_new_items(items: list[ScrapedItem], db: Session) -> list[ScrapedItem]:
    return [item for item in items if not is_duplicate(item.url, db)]
