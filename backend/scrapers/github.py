import logging
from datetime import datetime, timezone, timedelta

import httpx

from config import settings
from scrapers.base import BaseScraper, ScrapedItem

logger = logging.getLogger(__name__)

GITHUB_API = "https://api.github.com/search/repositories"
HEADERS = {
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
}


class GitHubScraper(BaseScraper):
    def fetch(self, limit: int = 10) -> list[ScrapedItem]:
        if settings.github_token:
            HEADERS["Authorization"] = f"Bearer {settings.github_token}"

        since = (datetime.now(timezone.utc) - timedelta(days=7)).strftime("%Y-%m-%d")
        query = f"topic:machine-learning pushed:>{since}"

        try:
            response = httpx.get(
                GITHUB_API,
                params={"q": query, "sort": "stars", "order": "desc", "per_page": limit},
                headers=HEADERS,
                timeout=10.0,
            )
            response.raise_for_status()
            repos = response.json().get("items", [])
        except Exception as e:
            logger.error(f"GitHub scraper failed: {e}")
            return []

        items = []
        for repo in repos:
            description = repo.get("description") or ""
            topics = repo.get("topics") or []
            raw = f"{description} Topics: {', '.join(topics)}".strip() if topics else description

            pushed_at = None
            if repo.get("pushed_at"):
                try:
                    pushed_at = datetime.fromisoformat(repo["pushed_at"].replace("Z", "+00:00"))
                except ValueError:
                    pass

            items.append(ScrapedItem(
                title=repo["full_name"],
                url=repo["html_url"],
                category=self.source.category,
                source_id=self.source.id,
                published_at=pushed_at,
                raw_description=raw,
            ))

        return items
