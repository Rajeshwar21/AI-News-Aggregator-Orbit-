import logging
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from models.source import Source
from models.feed_item import FeedItem
from scrapers.github import GitHubScraper
from services.deduplication import filter_new_items
from services.enrichment import enrich_items

logger = logging.getLogger(__name__)

SCRAPER_MAP = {
    "github": GitHubScraper,
}


def run_scrape_pipeline(db: Session, limit: int = 10) -> dict:
    sources = db.query(Source).filter(Source.status == "active").all()
    total_scraped = total_stored = 0

    for source in sources:
        scraper_cls = SCRAPER_MAP.get(source.category)
        if not scraper_cls:
            logger.info(f"No scraper for category '{source.category}', skipping {source.name}")
            continue

        logger.info(f"Scraping {source.name}...")
        scraper = scraper_cls(source)
        raw_items = scraper.fetch(limit=limit)
        total_scraped += len(raw_items)

        new_items = filter_new_items(raw_items, db)
        if not new_items:
            logger.info(f"No new items from {source.name}")
            continue

        enriched = enrich_items(new_items)

        for item in enriched:
            feed_item = FeedItem()
            feed_item.source_id = item.source_id
            feed_item.title = item.title
            feed_item.url = item.url
            feed_item.summary = item.summary
            feed_item.category = item.category
            feed_item.published_at = item.published_at
            db.add(feed_item)

        db.commit()

        # Update last_scraped_at on source
        source.last_scraped_at = datetime.now(timezone.utc)
        db.commit()

        total_stored += len(enriched)
        logger.info(f"Stored {len(enriched)} new items from {source.name}")

    return {"scraped": total_scraped, "new": total_stored, "stored": total_stored}
