import json
import logging

import httpx

from config import settings
from scrapers.base import ScrapedItem

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = (
    "You are a concise AI content summarizer. "
    "For each item, write exactly ONE sentence (max 25 words) describing what it is. "
    'Return a JSON array only: [{"index": 0, "summary": "..."}, ...]. '
    "No extra text outside the JSON."
)


def _call_gemma(prompt: str) -> str:
    response = httpx.post(
        settings.gemma_api_url,
        json={"model": settings.gemma_model, "system_prompt": SYSTEM_PROMPT, "input": prompt},
        timeout=60.0,
    )
    response.raise_for_status()
    outputs = response.json().get("output", [])
    for entry in outputs:
        if entry.get("type") == "message":
            return entry["content"]
    return "[]"


def enrich_batch(items: list[ScrapedItem]) -> list[ScrapedItem]:
    """Enrich a batch of items with Gemma-generated summaries. Returns items with .summary set."""
    if not items:
        return items

    # Build the prompt: one line per item
    lines = []
    for i, item in enumerate(items):
        desc = item.raw_description or item.title
        lines.append(f"Item {i}: {item.title} — {desc}")
    prompt = "\n".join(lines)

    try:
        raw = _call_gemma(prompt)
        # Extract JSON from response (model may wrap it in markdown)
        if "```" in raw:
            raw = raw.split("```")[1].lstrip("json").strip()
        summaries = json.loads(raw)
        index_map = {entry["index"]: entry["summary"] for entry in summaries}
        for i, item in enumerate(items):
            item.summary = index_map.get(i, None)
    except Exception as e:
        logger.warning(f"Enrichment failed for batch, storing without summaries: {e}")

    return items


def enrich_items(items: list[ScrapedItem], batch_size: int = 10) -> list[ScrapedItem]:
    """Enrich all items in batches of batch_size."""
    enriched = []
    for i in range(0, len(items), batch_size):
        batch = items[i : i + batch_size]
        enriched.extend(enrich_batch(batch))
    return enriched
