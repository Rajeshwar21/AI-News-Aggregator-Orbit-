from unittest.mock import MagicMock, patch
from datetime import datetime, timezone
from scrapers.github import GitHubScraper
from models.source import Source


def make_source():
    s = Source()
    s.id = 1
    s.name = "GitHub Trending (AI)"
    s.url = "https://api.github.com/search/repositories"
    s.category = "github"
    s.status = "active"
    return s


MOCK_API_RESPONSE = {
    "items": [
        {
            "full_name": "org/cool-llm",
            "html_url": "https://github.com/org/cool-llm",
            "description": "A fast open-source LLM inference engine",
            "stargazers_count": 1200,
            "pushed_at": "2026-05-09T06:00:00Z",
            "topics": ["llm", "ai", "inference"],
        },
        {
            "full_name": "org/vision-model",
            "html_url": "https://github.com/org/vision-model",
            "description": "Multimodal vision-language model",
            "stargazers_count": 800,
            "pushed_at": "2026-05-09T05:00:00Z",
            "topics": ["vision", "multimodal"],
        },
    ]
}


def test_github_scraper_returns_items():
    scraper = GitHubScraper(make_source())
    with patch("scrapers.github.httpx.get") as mock_get:
        mock_get.return_value = MagicMock(
            status_code=200,
            json=lambda: MOCK_API_RESPONSE,
        )
        items = scraper.fetch(limit=10)

    assert len(items) == 2


def test_github_scraper_maps_fields_correctly():
    scraper = GitHubScraper(make_source())
    with patch("scrapers.github.httpx.get") as mock_get:
        mock_get.return_value = MagicMock(
            status_code=200,
            json=lambda: MOCK_API_RESPONSE,
        )
        items = scraper.fetch(limit=10)

    first = items[0]
    assert first.title == "org/cool-llm"
    assert first.url == "https://github.com/org/cool-llm"
    assert first.category == "github"
    assert first.source_id == 1
    assert "LLM inference" in first.raw_description


def test_github_scraper_handles_missing_description():
    response = {
        "items": [
            {
                "full_name": "org/no-desc",
                "html_url": "https://github.com/org/no-desc",
                "description": None,
                "stargazers_count": 100,
                "pushed_at": "2026-05-09T04:00:00Z",
                "topics": [],
            }
        ]
    }
    scraper = GitHubScraper(make_source())
    with patch("scrapers.github.httpx.get") as mock_get:
        mock_get.return_value = MagicMock(status_code=200, json=lambda: response)
        items = scraper.fetch(limit=10)

    assert items[0].raw_description == ""


def test_github_scraper_returns_empty_on_api_error():
    scraper = GitHubScraper(make_source())
    with patch("scrapers.github.httpx.get") as mock_get:
        mock_get.side_effect = Exception("network error")
        items = scraper.fetch(limit=10)

    assert items == []
