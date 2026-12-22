import pytest

from main.services.trend.trend_news import NewsFeedError, build_news_search_url, parse_news_feed

ITEM = ("<item><title>{title} - Mint</title><link>{link}</link>"
        "<pubDate>Fri, 13 Jun 2025 07:00:00 GMT</pubDate><source>Mint</source></item>")


def test_the_feed_keeps_only_google_news_links_inside_the_period():
    feed = ("<rss><channel>" + ITEM.format(title="Gold jumps", link="https://news.google.com/a")
            + ITEM.format(title="Bad link", link="javascript:alert(1)") + "</channel></rss>").encode()

    articles = parse_news_feed(feed, "2025-06-12", "2025-06-13")

    assert [(a.title, a.publisher, a.published_date) for a in articles] == [("Gold jumps", "Mint", "2025-06-13")]
    assert parse_news_feed(feed, "2025-07-01", "2025-07-05") == []


def test_a_document_type_is_refused_and_the_query_follows_the_direction():
    with pytest.raises(NewsFeedError):
        parse_news_feed(b"<!DOCTYPE x><rss/>", "2025-06-12", "2025-06-13")
    url = build_news_search_url("fall", "2025-06-12", "2025-06-13")
    assert "falls" in url and "before%3A2025-06-15" in url
