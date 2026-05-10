from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class ScrapedItem:
    title: str
    url: str
    category: str
    source_id: int
    published_at: datetime | None = None
    summary: str | None = None
    raw_description: str = ""


class BaseScraper(ABC):
    def __init__(self, source):
        self.source = source

    @abstractmethod
    def fetch(self, limit: int = 10) -> list[ScrapedItem]:
        ...
