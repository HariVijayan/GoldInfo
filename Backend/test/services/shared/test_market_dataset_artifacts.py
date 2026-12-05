from main.services.shared import market_dataset_artifacts as artifacts
from main.services.shared.conversion import TROY_OUNCE_GRAMS

GOLD = {"ticker": "GC=F", "source": "s", "latest_observation_date": "2026-01-05",
        "observations": [{"date": "2026-01-02", "close": 3110.34768}, {"date": "2026-01-05", "close": 3200.0}]}
FX = {"ticker": "INR=X", "source": "s", "latest_observation_date": "2026-01-05",
      "observations": [{"date": "2026-01-02", "close": 80.0}]}
CONVERTED = {
    "gold_inr_per_ounce": [{"date": "2026-01-02", "gold_usd_per_ounce": 2000.0, "inr_per_usd": 80.0, "gold_inr_per_ounce": 160000.0}],
    "gold_inr_per_gram": [{"date": "2026-01-02", "gold_inr_per_ounce": 160000.0, "gold_inr_per_gram": 5144.0}],
}


def test_gold_artifacts_list_every_observation():
    ounce = artifacts.build_gold_usd_per_ounce_artifact(GOLD)
    gram = artifacts.build_gold_usd_per_gram_artifact(GOLD)

    assert ounce["filename"] == artifacts.FILENAME_GOLD_USD_PER_OUNCE and ounce["row_count"] == 2
    assert gram["content"].splitlines()[1] == f"2026-01-02,{3110.34768 / TROY_OUNCE_GRAMS}"


def test_exchange_rate_artifact():
    artifact = artifacts.build_usd_inr_artifact(FX)

    assert artifact["content"] == "date,inr_per_usd\n2026-01-02,80.0\n"


def test_converted_artifacts_keep_their_columns():
    ounce = artifacts.build_gold_inr_per_ounce_artifact(CONVERTED)
    gram = artifacts.build_gold_inr_per_gram_artifact(CONVERTED)

    assert ounce["content"].splitlines()[0] == "date,gold_usd_per_ounce,inr_per_usd,gold_inr_per_ounce"
    assert gram["filename"] == artifacts.FILENAME_GOLD_INR_PER_GRAM
    assert gram["content"].splitlines()[1] == "2026-01-02,160000.0,5144.0"
