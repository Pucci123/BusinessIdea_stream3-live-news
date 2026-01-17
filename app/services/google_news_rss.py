from typing import List, Dict, Any, Optional
from datetime import datetime, timezone
import feedparser
from dateutil import parser as dateparser

from app.utils.text import to_query_param


def build_google_news_rss_url(
    query: str,
    lang: str = "en-CA",
    geo: str = "CA",
    ceid: str = "CA:en",
) -> str:
    """
    Google News RSS search endpoint.
    - lang: UI language (e.g., en-CA, en-US)
    - geo: 2-letter country (e.g., CA, US)
    - ceid: edition id (e.g., CA:en, US:en)
    """
    q = to_query_param(query)
    return f"https://news.google.com/rss/search?q={q}&hl={lang}&gl={geo}&ceid={ceid}"


def _parse_datetime(value: Optional[str]) -> str:
    """
    Convert various pubDate formats to ISO8601 UTC.
    """
    if not value:
        return datetime.now(timezone.utc).isoformat()
    try:
        dt = dateparser.parse(value)
        if not dt.tzinfo:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc).isoformat()
    except Exception:
        return datetime.now(timezone.utc).isoformat()


def fetch_google_news(
    query: str,
    limit: int = 10,
    lang: str = "en-CA",
    geo: str = "CA",
    ceid: str = "CA:en",
) -> List[Dict[str, Any]]:
    """
    Returns a list of news items with:
    title, url, source, published_at, snippet
    """
    url = build_google_news_rss_url(query=query, lang=lang, geo=geo, ceid=ceid)
    feed = feedparser.parse(url)

    items: List[Dict[str, Any]] = []
    seen_urls = set()
    seen_titles = set()

    for e in feed.entries:
        title = (getattr(e, "title", "") or "").strip()
        link = (getattr(e, "link", "") or "").strip()
        summary = (getattr(e, "summary", "") or "").strip()

        # Google News often stores source in 'source.title'
        source_name = ""
        src = getattr(e, "source", None)
        if src and isinstance(src, dict):
            source_name = (src.get("title") or "").strip()

        published_at = _parse_datetime(getattr(e, "published", None) or getattr(e, "updated", None))

        if not title or not link:
            continue

        # Dedupe (very common in Google News)
        if link in seen_urls or title.lower() in seen_titles:
            continue
        seen_urls.add(link)
        seen_titles.add(title.lower())

        items.append({
            "title": title,
            "url": link,
            "source": source_name,
            "published_at": published_at,
            "snippet": summary[:300]  # keep short for tokens
        })

        if len(items) >= max(1, min(limit, 50)):
            break

    return items
