from main.services.trend.trend_detection import detect_trend_periods


def _rows(prices):
    return [{"date": f"2026-01-{day:02d}", "gold_inr_per_gram": price} for day, price in enumerate(prices, 1)]


def test_the_peak_is_the_inference_date_and_the_trend_ends_the_day_before():
    # Flat fall into day 3, ten days of rises, then the turn.
    prices = [103, 101, 100] + [100 + 2 * step for step in range(1, 11)] + [114, 110, 108]

    spikes = [p for p in detect_trend_periods(_rows(prices), 5, 3, 0.35) if p.direction == "spike"]

    assert len(spikes) == 1
    assert (spikes[0].trend_start_date, spikes[0].trend_end_date, spikes[0].inference_date) == (
        "2026-01-03", "2026-01-12", "2026-01-13")
    assert spikes[0].move_pct == 20.0


def test_a_trend_that_has_not_turned_is_not_reported():
    assert detect_trend_periods(_rows([100 + step for step in range(15)]), 3, 3, 0.35) == []
