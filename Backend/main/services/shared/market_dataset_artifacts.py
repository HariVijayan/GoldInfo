"""
Artifacts for the market datasets themselves: gold in dollars, the exchange
rate, and gold converted to rupees. The Historical analysis and the Forecast
both start from these same files.
"""

from __future__ import annotations

from typing import Any, Mapping

from main.services.shared.artifact_files import ArtifactFile, build_csv_artifact
from main.services.shared.conversion import TROY_OUNCE_GRAMS
from main.services.shared.market_data import GoldHistory, UsdInrHistory

FILENAME_GOLD_USD_PER_OUNCE = "gold_usd_per_ounce.csv"
FILENAME_GOLD_USD_PER_GRAM = "gold_usd_per_gram.csv"
FILENAME_USD_INR = "usd_inr.csv"
FILENAME_GOLD_INR_PER_OUNCE = "gold_inr_per_ounce.csv"
FILENAME_GOLD_INR_PER_GRAM = "gold_inr_per_gram.csv"


def build_gold_usd_per_ounce_artifact(gold_history: GoldHistory) -> ArtifactFile:
    return build_csv_artifact(
        filename=FILENAME_GOLD_USD_PER_OUNCE,
        description=(
            f"Gold closing price in USD per troy ounce "
            f"({gold_history['ticker']}), all retrieved dates, "
            "before alignment with USD/INR."
        ),
        column_names=["date", "gold_usd_per_ounce"],
        rows=[
            {
                "date": observation["date"],
                "gold_usd_per_ounce": observation["close"],
            }
            for observation in gold_history["observations"]
        ],
    )


def build_gold_usd_per_gram_artifact(gold_history: GoldHistory) -> ArtifactFile:
    return build_csv_artifact(
        filename=FILENAME_GOLD_USD_PER_GRAM,
        description=(
            "Gold closing price in USD per gram, derived as USD per "
            f"troy ounce divided by {TROY_OUNCE_GRAMS} grams. Uses all "
            "retrieved gold dates."
        ),
        column_names=["date", "gold_usd_per_gram"],
        rows=[
            {
                "date": observation["date"],
                "gold_usd_per_gram": observation["close"] / TROY_OUNCE_GRAMS,
            }
            for observation in gold_history["observations"]
        ],
    )


def build_usd_inr_artifact(usd_inr_history: UsdInrHistory) -> ArtifactFile:
    return build_csv_artifact(
        filename=FILENAME_USD_INR,
        description=(
            f"USD/INR exchange rate ({usd_inr_history['ticker']}), "
            "expressed as INR per 1 USD, all retrieved dates, before "
            "alignment with gold."
        ),
        column_names=["date", "inr_per_usd"],
        rows=[
            {"date": observation["date"], "inr_per_usd": observation["close"]}
            for observation in usd_inr_history["observations"]
        ],
    )


def build_gold_inr_per_ounce_artifact(
    converted_data: Mapping[str, Any],
) -> ArtifactFile:
    return build_csv_artifact(
        filename=FILENAME_GOLD_INR_PER_OUNCE,
        description=(
            "Gold in INR per troy ounce on dates present in both source "
            "series (inner join, no interpolation). Shows the USD price "
            "and exchange rate used for each date."
        ),
        column_names=[
            "date",
            "gold_usd_per_ounce",
            "inr_per_usd",
            "gold_inr_per_ounce",
        ],
        rows=converted_data["gold_inr_per_ounce"],
    )


def build_gold_inr_per_gram_artifact(
    converted_data: Mapping[str, Any],
) -> ArtifactFile:
    return build_csv_artifact(
        filename=FILENAME_GOLD_INR_PER_GRAM,
        description=(
            "Gold in INR per gram on aligned dates. This is the dataset "
            "the statistics in the analysis report are calculated from."
        ),
        column_names=["date", "gold_inr_per_ounce", "gold_inr_per_gram"],
        rows=converted_data["gold_inr_per_gram"],
    )
