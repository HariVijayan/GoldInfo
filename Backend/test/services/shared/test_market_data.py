import pandas as pd
import pytest

from main.services.shared import market_data


def _patch_download(monkeypatch, frame_or_error):
    def fake_download(*arguments, **keywords):
        if isinstance(frame_or_error, Exception):
            raise frame_or_error
        return frame_or_error

    monkeypatch.setattr(market_data.yf, "download", fake_download)


def _frame(values, dates=("2026-01-05", "2026-01-02")):
    return pd.DataFrame({"Close": values}, index=pd.to_datetime(list(dates)))


def test_gold_history_is_sorted_and_labelled(monkeypatch):
    _patch_download(monkeypatch, _frame([2010.5, 2000.0]))

    history = market_data.get_gold_history(period="1mo")

    assert [row["date"] for row in history["observations"]] == ["2026-01-02", "2026-01-05"]
    assert history["observations"][0]["close"] == 2000.0
    assert history["ticker"] == "GC=F"
    assert history["latest_observation_date"] == "2026-01-05"
    assert history["source"] == market_data.SOURCE


def test_usd_inr_history_uses_its_own_ticker(monkeypatch):
    _patch_download(monkeypatch, _frame([84.1, 84.0]))

    assert market_data.get_usd_inr_history(period="1mo")["ticker"] == "INR=X"


def test_multiindex_columns_from_newer_yfinance_are_handled(monkeypatch):
    columns = pd.MultiIndex.from_tuples([("Close", "GC=F")])
    frame = pd.DataFrame([[2000.0]], columns=columns, index=pd.to_datetime(["2026-01-02"]))
    _patch_download(monkeypatch, frame)

    assert market_data.get_gold_history(period="5d")["observations"][0]["close"] == 2000.0


def test_missing_values_are_dropped(monkeypatch):
    _patch_download(monkeypatch, _frame([float("nan"), 2000.0]))

    assert len(market_data.get_gold_history(period="1mo")["observations"]) == 1


@pytest.mark.parametrize(
    "bad_download",
    [pd.DataFrame(), pd.DataFrame({"Open": [1.0]}, index=pd.to_datetime(["2026-01-02"])),
     _frame([float("nan"), float("nan")]), RuntimeError("network down")],
)
def test_bad_downloads_raise_runtime_error(monkeypatch, bad_download):
    _patch_download(monkeypatch, bad_download)

    with pytest.raises(RuntimeError):
        market_data.get_gold_history(period="1mo")
