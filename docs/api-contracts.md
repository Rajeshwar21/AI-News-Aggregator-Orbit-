# Orbit — API Contracts

Base URL (development): `http://localhost:8000`
All responses are JSON. All list endpoints are paginated.

---

## Feed

### `GET /api/feed`

Returns a ranked, paginated list of feed items.

**Query params:**

| Param | Type | Default | Description |
|---|---|---|---|
| `source` | string | (all) | Comma-separated category filter: `github,youtube` |
| `page` | integer | 1 | Page number (1-indexed) |
| `limit` | integer | 20 | Items per page (max 50) |

**Response 200:**
```json
{
  "items": [
    {
      "id": 42,
      "title": "LLaMA 4 released by Meta",
      "url": "https://github.com/meta-llama/llama4",
      "summary": "Meta released LLaMA 4 with improved reasoning. Available in 8B and 70B variants.",
      "category": "github",
      "source_name": "GitHub Trending (AI)",
      "published_at": "2026-05-09T08:00:00Z",
      "scraped_at": "2026-05-09T08:05:00Z",
      "user_rating": null
    }
  ],
  "total": 134,
  "page": 1,
  "limit": 20,
  "pages": 7
}
```

**Notes:**
- `user_rating` is `"up"`, `"down"`, or `null`
- Items ordered by ranking score DESC, then `scraped_at` DESC for equal scores

---

### `GET /api/feed/{item_id}`

Returns a single feed item by ID.

**Response 200:** Single item object (same shape as items array entry above).

**Response 404:**
```json
{ "detail": "Item not found" }
```

---

## Feedback

### `POST /api/feedback`

Records a thumbs up or thumbs down on a feed item.

**Request body:**
```json
{
  "item_id": 42,
  "rating": "up"
}
```

**Validation:** `rating` must be `"up"` or `"down"`. `item_id` must exist.

**Response 201:**
```json
{
  "id": 7,
  "item_id": 42,
  "rating": "up",
  "created_at": "2026-05-09T09:00:00Z"
}
```

---

## Sources

### `GET /api/sources`

Returns all sources.

**Query params:** `status` — filter by `active`, `paused`, or `deprecated` (default: all)

**Response 200:**
```json
{
  "sources": [
    {
      "id": 1,
      "name": "GitHub Trending (AI)",
      "url": "https://github.com/trending?l=python&since=daily",
      "category": "github",
      "status": "active",
      "created_at": "2026-05-09T00:00:00Z",
      "last_scraped_at": "2026-05-09T08:05:00Z"
    }
  ]
}
```

---

### `POST /api/sources`

Adds a new source.

**Request body:**
```json
{
  "name": "Yannic Kilcher",
  "url": "https://www.youtube.com/@YannicKilcher",
  "category": "youtube"
}
```

**Response 201:** Full source object with `id`, `status: "active"`, `created_at`, `last_scraped_at: null`.

---

### `PATCH /api/sources/{id}`

Updates name, category, or status. All fields optional.

**Request body:**
```json
{
  "name": "Yannic Kilcher — ML Papers",
  "status": "paused"
}
```

**Response 200:** Updated source object.
**Response 404:** `{ "detail": "Source not found" }`

**Notes:** Setting `status: "deprecated"` excludes the source from scraper runs permanently.
Hard delete is not supported.

---

## Health

### `GET /api/health`

**Response 200:**
```json
{
  "status": "ok",
  "db": "connected",
  "gemma": "reachable"
}
```

**Response 503** (Gemma not running):
```json
{
  "status": "degraded",
  "db": "connected",
  "gemma": "unreachable"
}
```

---

## HTTP Status Codes

| Code | Meaning |
|---|---|
| 200 | Success |
| 201 | Created |
| 404 | Not found |
| 422 | Validation error |
| 503 | Service unavailable |
