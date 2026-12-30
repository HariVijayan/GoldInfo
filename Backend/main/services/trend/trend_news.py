"""Searches the Google News RSS feed for headlines from a trend period."""

from __future__ import annotations

import logging
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ElementTree
from dataclasses import dataclass
from datetime import date, timedelta
from email.utils import parsedate_to_datetime

from main.services.trend.trend_detection import DIRECTION_SPIKE

logger = logging.getLogger("app.trend_news")

NEWS_SEARCH_URL = "https://news.google.com/rss/search"
ALLOWED_LINK_PREFIX = "https://news.google.com/"
MAXIMUM_FEED_BYTES = 2 * 1024 * 1024
MAXIMUM_TITLE_CHARACTERS = 300

SPIKE_QUERY = "gold price (surge OR rally OR jumps)"
FALL_QUERY = "gold price (falls OR drops OR slumps)"


class NewsFeedError(Exception):
    """The feed could not be downloaded or read."""


@dataclass(frozen=True)
class NewsArticle:
    """One headline with its link, publisher and date."""

    title: str
    link: str
    publisher: str
    published_date: str


def build_news_search_url(direction: str, start_date: str, inference_date: str) -> str:
    """The Google News search for one trend period."""
    query = SPIKE_QUERY if direction == DIRECTION_SPIKE else FALL_QUERY
    # "before" excludes its own day; two extra days catch the reports on the turn.
    before = date.fromisoformat(inference_date) + timedelta(days=2)
    parameters = {
        "q": f"{query} after:{start_date} before:{before.isoformat()}",
        "hl": "en-IN",
        "gl": "IN",
        "ceid": "IN:en",
    }
    return f"{NEWS_SEARCH_URL}?{urllib.parse.urlencode(parameters)}"


def parse_news_feed(feed_bytes: bytes, start_date: str, inference_date: str) -> list[NewsArticle]:
    """The dated, linkable articles of the feed that fall inside the period."""

    # A news feed never needs a document type; refusing it blocks entity attacks.
    if b"<!DOCTYPE" in feed_bytes or b"<!ENTITY" in feed_bytes:
        raise NewsFeedError("The news feed contained a document type declaration.")
    try:
        root = ElementTree.fromstring(feed_bytes)
    except ElementTree.ParseError as exc:
        raise NewsFeedError("The news feed was not valid XML.") from exc

    latest_date = date.fromisoformat(inference_date) + timedelta(days=2)
    articles: list[NewsArticle] = []
    seen_titles: set[str] = set()

    for item in root.iter("item"):
        publisher = (item.findtext("source") or "").strip()
        title = (item.findtext("title") or "").strip().removesuffix(f" - {publisher}").strip()
        link = (item.findtext("link") or "").strip()
        try:
            published = parsedate_to_datetime((item.findtext("pubDate") or "").strip()).date()
        except (TypeError, ValueError):
            continue
        if not title or not link.startswith(ALLOWED_LINK_PREFIX):
            continue
        if not date.fromisoformat(start_date) <= published <= latest_date:
            continue
        if title.lower() in seen_titles:
            continue
        seen_titles.add(title.lower())
        articles.append(
            NewsArticle(
                title=title[:MAXIMUM_TITLE_CHARACTERS],
                link=link,
                publisher=publisher or "Unknown publisher",
                published_date=published.isoformat(),
            )
        )
    return articles


def fetch_news_articles(
    direction: str, start_date: str, inference_date: str, timeout_seconds: float
) -> list[NewsArticle]:
    """Download and parse the headlines of a period."""
    request = urllib.request.Request(
        build_news_search_url(direction, start_date, inference_date),
        headers={"User-Agent": "Mozilla/5.0 (GoldTrends news reader)"},
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout_seconds) as response:
            feed_bytes = response.read(MAXIMUM_FEED_BYTES + 1)
    except OSError as exc:
        logger.warning("News search failed for %s to %s: %s", start_date, inference_date, exc)
        raise NewsFeedError("Google News could not be reached.") from exc
    if len(feed_bytes) > MAXIMUM_FEED_BYTES:
        raise NewsFeedError("The news feed was larger than expected.")
    return parse_news_feed(feed_bytes, start_date, inference_date)
