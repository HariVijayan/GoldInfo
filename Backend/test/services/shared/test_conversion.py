import pytest

from main.services.shared.conversion import TROY_OUNCE_GRAMS, convert_gold_history
from main.services.shared.market_data import get_gold_history, get_usd_inr_history


def _history(ticker, rows):
    return {
        "ticker": ticker,
        "source": "test",
        "observations": [{"date": date, "close": close} for date, close in rows],
        "latest_observation_date": rows[-1][0],
    }


def test_gold_is_converted_to_rupees_per_ounce_and_gram():
    gold = _history("GC=F", [("2026-01-02", 2000.0), ("2026-01-05", 2100.0)])
    fx = _history("INR=X", [("2026-01-02", 80.0), ("2026-01-05", 90.0)])

    converted = convert_gold_history(gold, fx, "1mo")

    assert converted["gold_inr_per_ounce"][0]["gold_inr_per_ounce"] == pytest.approx(160000.0)
    assert converted["gold_inr_per_gram"][1]["gold_inr_per_gram"] == pytest.approx(
        2100.0 * 90.0 / TROY_OUNCE_GRAMS
    )
    assert converted["metadata"]["gold_inr_per_gram"]["observation_count"] == 2


def test_only_dates_present_in_both_series_are_kept():
    gold = _history("GC=F", [("2026-01-02", 2000.0), ("2026-01-05", 2100.0), ("2026-01-06", 2110.0)])
    fx = _history("INR=X", [("2026-01-02", 80.0), ("2026-01-06", 81.0)])

    converted = convert_gold_history(gold, fx, "1mo")

    assert [row["date"] for row in converted["gold_inr_per_gram"]] == ["2026-01-02", "2026-01-06"]


def test_series_with_no_common_date_are_rejected():
    gold = _history("GC=F", [("2026-01-02", 2000.0)])
    fx = _history("INR=X", [("2026-01-09", 80.0)])

    with pytest.raises(ValueError):
        convert_gold_history(gold, fx, "1mo")


def test_nonpositive_prices_are_rejected():
    gold = _history("GC=F", [("2026-01-02", -5.0)])
    fx = _history("INR=X", [("2026-01-02", 80.0)])

    with pytest.raises(ValueError):
        convert_gold_history(gold, fx, "1mo")


def test_synthetic_market_round_trip(synthetic_market):
    converted = convert_gold_history(
        get_gold_history(period="1y"), get_usd_inr_history(period="1y"), "1y"
    )

    assert len(converted["gold_inr_per_gram"]) > 200
