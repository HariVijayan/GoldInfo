from main.services.trend.headline_relevance import score_headlines


def test_gold_market_news_outranks_unrelated_and_opposite_headlines():
    market, medal, opposite = score_headlines(
        ["Gold prices surge as war fears grip markets", "India wins gold medal in hockey final",
         "Gold prices slump as war fears fade"], "spike")

    assert market > 0.5 > medal and market > opposite
    assert score_headlines([], "fall") == []
