from services.deduplication import is_duplicate, filter_new_items
from models.feed_item import FeedItem
from models.source import Source
from scrapers.base import ScrapedItem


def _make_feed_item(db, url="https://github.com/org/existing-repo"):
    source = Source()
    source.name = "GitHub"
    source.url = "https://github.com"
    source.category = "github"
    source.status = "active"
    db.add(source)
    db.flush()

    item = FeedItem()
    item.source_id = source.id
    item.title = "Existing Repo"
    item.url = url
    item.category = "github"
    db.add(item)
    db.commit()
    return item


def _make_scraped(url="https://github.com/org/new-repo"):
    return ScrapedItem(
        title="New Repo",
        url=url,
        category="github",
        source_id=1,
        raw_description="Something new",
    )


def test_is_duplicate_returns_true_for_existing_url(db):
    _make_feed_item(db, "https://github.com/org/existing-repo")
    assert is_duplicate("https://github.com/org/existing-repo", db) is True


def test_is_duplicate_returns_false_for_new_url(db):
    assert is_duplicate("https://github.com/org/brand-new", db) is False


def test_filter_new_items_removes_duplicates(db):
    _make_feed_item(db, "https://github.com/org/already-seen")
    items = [
        _make_scraped("https://github.com/org/already-seen"),
        _make_scraped("https://github.com/org/fresh"),
    ]
    new_items = filter_new_items(items, db)
    assert len(new_items) == 1
    assert new_items[0].url == "https://github.com/org/fresh"


def test_filter_new_items_all_new(db):
    items = [_make_scraped("https://github.com/org/a"), _make_scraped("https://github.com/org/b")]
    new_items = filter_new_items(items, db)
    assert len(new_items) == 2


def test_filter_new_items_all_duplicates(db):
    _make_feed_item(db, "https://github.com/org/dup")
    items = [_make_scraped("https://github.com/org/dup")]
    new_items = filter_new_items(items, db)
    assert new_items == []
