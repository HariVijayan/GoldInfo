import numpy as np
import pytest

from main.services.forecast import forecasting_models as models

WEEKLY = models.WEEKLY_PROFILE


@pytest.fixture(scope="module")
def log_prices():
    random_generator = np.random.default_rng(3)
    return np.cumsum(random_generator.normal(0.001, 0.02, 400)) + 6.0


def test_both_frequency_profiles_are_registered():
    assert set(models.FREQUENCY_PROFILES) == {"weekly", "daily"}
    assert WEEKLY.recent_window_length == WEEKLY.mean_reversion_window + 30


def test_feature_names_match_the_feature_frame_columns(log_prices):
    frame = models.compute_feature_frame(log_prices, WEEKLY)

    assert list(frame.columns) == models.get_feature_names(WEEKLY)


def test_the_fast_latest_row_matches_the_full_feature_frame(log_prices):
    frame = models.compute_feature_frame(log_prices, WEEKLY)
    recent = log_prices[-WEEKLY.recent_window_length:]

    latest = models.compute_latest_feature_row(recent, WEEKLY)

    assert latest == pytest.approx(frame.iloc[-1].to_numpy(), rel=1e-9, abs=1e-12)


def test_features_never_use_future_prices(log_prices):
    full_frame = models.compute_feature_frame(log_prices, WEEKLY)
    truncated_frame = models.compute_feature_frame(log_prices[:300], WEEKLY)

    assert truncated_frame.iloc[-1].to_numpy() == pytest.approx(full_frame.iloc[299].to_numpy())


def test_training_matrix_pairs_features_with_the_next_return(log_prices):
    features, targets = models.build_training_matrix(log_prices, WEEKLY)

    assert features.shape[0] == targets.shape[0] > 100
    assert features.shape[1] == len(models.get_feature_names(WEEKLY))
    assert np.isfinite(features).all() and np.isfinite(targets).all()


def test_too_little_history_is_rejected():
    with pytest.raises(ValueError):
        models.build_training_matrix(np.linspace(6.0, 6.1, 10), WEEKLY)


def test_a_fitted_model_forecasts_a_finite_path_within_the_return_limit(log_prices):
    fitted = models.fit_series_model(log_prices, WEEKLY)

    path = models.forecast_log_price_path(fitted, log_prices, 13, WEEKLY)

    assert fitted.out_of_fold_residuals is not None and fitted.selected_alpha > 0
    assert len(path) == 13 and np.isfinite(path).all()
    step_moves = np.abs(np.diff(np.concatenate([[log_prices[-1]], path])))
    assert (step_moves <= fitted.maximum_return_magnitude + 1e-12).all()


def test_fitting_without_residuals_skips_that_work(log_prices):
    assert models.fit_series_model(log_prices, WEEKLY, estimate_residuals=False).out_of_fold_residuals is None


def test_interval_bounds_surround_the_path_and_widen_with_the_horizon():
    path = np.log(np.full(5, 100.0))

    lower, upper = models.build_interval_bounds(path, residual_std=0.02)

    assert (lower < 100).all() and (upper > 100).all()
    assert np.all(np.diff(upper - lower) > 0)


def test_backtest_compares_the_model_with_a_no_change_guess(log_prices):
    gold = np.exp(log_prices)
    backtest = models.run_walk_forward_backtest(gold, np.full(len(gold), 80.0), 31.1034768, WEEKLY)

    assert backtest is not None and backtest["origin_count"] >= 3
    first_result = backtest["results"]["gold_inr_per_gram"][0]
    assert {"horizon_label", "model_mape_pct", "naive_mape_pct", "model_beats_naive"} <= set(first_result)


def test_backtest_needs_enough_history():
    prices = np.exp(np.linspace(6.0, 6.2, 80))

    assert models.run_walk_forward_backtest(prices, np.full(80, 80.0), 31.1, WEEKLY) is None
