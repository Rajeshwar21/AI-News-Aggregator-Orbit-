from unittest.mock import patch
from models.source import Source
from models.feed_item import FeedItem


def _seed_source(db):
    s = Source()
    s.name = "GitHub Trending"
    s.url = "https://github.com/trending"
    s.category = "github"
    s.status = "active"
    db.add(s)
    db.flush()
    return s


def _seed_item(db, source_id, title="Test Repo", url="https://github.com/org/repo"):
    item = FeedItem()
    item.source_id = source_id
    item.title = title
    item.url = url
    item.summary = "A great AI repo."
    item.category = "github"
    db.add(item)
    db.commit()
    return item


def test_feed_returns_empty_when_no_items(client):
    response = client.get("/api/feed")
    assert response.status_code == 200
    data = response.json()
    assert data["items"] == []
    assert data["total"] == 0


def test_feed_returns_items(client, db):
    source = _seed_source(db)
    _seed_item(db, source.id, "Repo A", "https://github.com/org/a")
    _seed_item(db, source.id, "Repo B", "https://github.com/org/b")

    response = client.get("/api/feed")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 2
    assert len(data["items"]) == 2


def test_feed_filters_by_source(client, db):
    source = _seed_source(db)
    _seed_item(db, source.id, "GitHub Repo", "https://github.com/org/gh")

    response = client.get("/api/feed?source=github")
    assert response.status_code == 200
    assert response.json()["total"] == 1

    response = client.get("/api/feed?source=youtube")
    assert response.status_code == 200
    assert response.json()["total"] == 0


def test_feed_pagination(client, db):
    source = _seed_source(db)
    for i in range(5):
        _seed_item(db, source.id, f"Repo {i}", f"https://github.com/org/repo-{i}")

    response = client.get("/api/feed?page=1&limit=2")
    data = response.json()
    assert len(data["items"]) == 2
    assert data["total"] == 5
    assert data["pages"] == 3


def test_feed_item_has_correct_shape(client, db):
    source = _seed_source(db)
    _seed_item(db, source.id)

    data = client.get("/api/feed").json()
    item = data["items"][0]
    assert "id" in item
    assert "title" in item
    assert "url" in item
    assert "summary" in item
    assert "category" in item
    assert "source_name" in item
    assert "scraped_at" in item
    assert "user_rating" in item


def test_scrape_endpoint_triggers_pipeline(client):
    with patch("routers.feed.run_scrape_pipeline") as mock_pipeline:
        mock_pipeline.return_value = {"scraped": 10, "new": 8, "stored": 8}
        response = client.post("/api/scrape")

    assert response.status_code == 200
    data = response.json()
    assert "scraped" in data
    assert "stored" in data
