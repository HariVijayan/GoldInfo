import logging
import threading
import time
from typing import TypedDict

import pandas as pd
import yfinance as yf

logger = logging.getLogger("app.market_data")

GOLD_TICKER = "GC=F"
USD_INR_TICKER = "INR=X"

SOURCE = "Yahoo Finance via yfinance"

# The periods the market data provider understands.
SUPPORTED_HISTORY_PERIODS = (
    "5d",
    "1mo",
    "3mo",
    "6mo",
    "1y",
    "2y",
    "5y",
    "10y",
    "ytd",
    "max",
)

# Older yfinance releases share state between concurrent downloads, which could
# mix up results (and those would then be saved). One download at a time.
_download_lock = threading.Lock()

class MarketObservation(TypedDict):
    """One dated closing price."""

    date: str
    close: float

class GoldObservation(MarketObservation):
    """A closing price of gold."""

class ExchangeRateObservation(MarketObservation):
    """A closing exchange rate."""

class GoldHistory(TypedDict):
    """Gold observations with their ticker and source."""

    ticker: str
    source: str
    observations: list[GoldObservation]
    latest_observation_date: str

class UsdInrHistory(TypedDict):
    """Exchange rate observations with their ticker and source."""

    ticker: str
    source: str
    observations: list[ExchangeRateObservation]
    latest_observation_date: str

def _download_close_observations(
    ticker: str,
    period: str,
    instrument_name: str,
    interval: str = "1d",
) -> list[MarketObservation]:
    """
    Download and normalize daily closing-price observations.

    Handles both regular and MultiIndex column formats returned by
    yfinance.
    """

    logger.info(
        "Downloading %s (ticker=%s period=%s interval=%s)",
        instrument_name,
        ticker,
        period,
        interval,
    )
    download_started_at = time.perf_counter()

    try:
        with _download_lock:
            data = yf.download(
                ticker,
                period=period,
                interval=interval,
                auto_adjust=False,
                progress=False,
            )
    except Exception as exc:
        logger.warning("Download of %s failed: %s", ticker, exc)
        raise RuntimeError(
            f"Failed to retrieve {instrument_name} data: {exc}"
        ) from exc

    if data.empty:
        raise RuntimeError(
            f"No historical data returned for ticker {ticker}."
        )

    # Locate the Close column, including when yfinance returns
    # MultiIndex columns.
    close = None

    if "Close" in data.columns:
        close = data["Close"]
    elif isinstance(data.columns, pd.MultiIndex):
        for level in range(data.columns.nlevels):
            if "Close" in data.columns.get_level_values(level):
                close = data.xs("Close", axis=1, level=level)
                break

    if close is None:
        raise RuntimeError(
            f"Historical data for {ticker} does not contain "
            "a Close price column."
        )

    # A download may return a DataFrame instead of a Series,
    # depending on the yfinance version and column format.
    if isinstance(close, pd.DataFrame):
        if ticker in close.columns:
            close = close[ticker]
        elif len(close.columns) == 1:
            close = close.iloc[:, 0]
        else:
            raise RuntimeError(
                f"Historical data for {ticker} contains multiple "
                "closing-price columns."
            )

    close = close.dropna()

    if close.empty:
        raise RuntimeError(
            f"No usable closing-price observations returned for {ticker}."
        )

    observations: list[MarketObservation] = []

    for timestamp, value in close.items():
        observations.append(
            {
                "date": timestamp.strftime("%Y-%m-%d"),
                "close": float(value),
            }
        )

    observations.sort(key=lambda observation: observation["date"])

    logger.info(
        "Downloaded %d %s observations (%s to %s) in %.1fs",
        len(observations),
        ticker,
        observations[0]["date"],
        observations[-1]["date"],
        time.perf_counter() - download_started_at,
    )
    return observations


def get_gold_history(
    period: str,
    ticker: str = GOLD_TICKER,
    interval: str = "1d",
) -> GoldHistory:
    """Download the gold futures history."""
    observations = _download_close_observations(
        ticker=ticker,
        period=period,
        instrument_name="gold futures",
        interval=interval,
    )

    return {
        "ticker": ticker,
        "source": SOURCE,
        "observations": observations,
        "latest_observation_date": observations[-1]["date"],
    }


def get_usd_inr_history(
    period: str,
    ticker: str = USD_INR_TICKER,
    interval: str = "1d",
) -> UsdInrHistory:
    """Download the USD/INR history."""
    observations = _download_close_observations(
        ticker=ticker,
        period=period,
        instrument_name="USD/INR exchange-rate",
        interval=interval,
    )

    return {
        "ticker": ticker,
        "source": SOURCE,
        "observations": observations,
        "latest_observation_date": observations[-1]["date"],
    }
