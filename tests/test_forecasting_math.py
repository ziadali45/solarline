"""Exact-value and refusal tests for yield forecasting arithmetic."""

import pytest

from solarline.errors import InputError
from solarline.forecasting_math import (
    capacity_factor_bp,
    cloud_cover_derated_yield_wh,
    confidence_interval_width_wh,
    curtailment_forecast_wh,
    day_ahead_export_estimate_wh,
    expected_yield_wh,
    forecast_error_bp,
    forecast_skill_vs_persistence_bp,
    p90_yield_wh,
    ramp_rate_w_per_minute,
    seasonal_index_bp,
    specific_yield_wh_per_kw,
)


def test_expected_yield_from_irradiance_and_performance_ratio() -> None:
    assert expected_yield_wh(100_000, 5_000, 8_000) == 400_000
    assert expected_yield_wh(100_000, 0, 8_000) == 0
    assert expected_yield_wh(10_000, 1_000, 10_000) == 10_000


def test_forecast_error_keeps_sign_and_truncates_toward_zero() -> None:
    assert forecast_error_bp(110_000, 100_000) == 1_000
    assert forecast_error_bp(90_000, 100_000) == -1_000
    assert forecast_error_bp(100_001, 300_000) == -6_666
    assert forecast_error_bp(50_000, 0) is None


def test_p90_haircut_derates_median_forecast() -> None:
    assert p90_yield_wh(400_000, 1_200) == 352_000
    assert p90_yield_wh(400_000, 0) == 400_000
    assert p90_yield_wh(400_000, 10_000) == 0


def test_seasonal_index_relative_to_average_month() -> None:
    assert seasonal_index_bp(120_000, 100_000) == 12_000
    assert seasonal_index_bp(50_000, 100_000) == 5_000
    assert seasonal_index_bp(50_000, 0) is None


def test_cloud_cover_dims_only_the_covered_share() -> None:
    assert cloud_cover_derated_yield_wh(100_000, 5_000, 8_000) == 60_000
    assert cloud_cover_derated_yield_wh(100_000, 0, 8_000) == 100_000
    assert cloud_cover_derated_yield_wh(100_000, 10_000, 10_000) == 0


def test_skill_scores_model_against_persistence() -> None:
    assert forecast_skill_vs_persistence_bp(800, 1_000) == 2_000
    assert forecast_skill_vs_persistence_bp(1_200, 1_000) == -2_000
    assert forecast_skill_vs_persistence_bp(0, 0) is None


def test_export_estimate_serves_load_then_respects_limit() -> None:
    assert day_ahead_export_estimate_wh(500_000, 200_000, 250_000) == 250_000
    assert day_ahead_export_estimate_wh(500_000, 200_000, 400_000) == 300_000
    assert day_ahead_export_estimate_wh(100_000, 200_000, 250_000) == 0


def test_ramp_rate_preserves_direction() -> None:
    assert ramp_rate_w_per_minute(10_000, 40_000, 10) == 3_000
    assert ramp_rate_w_per_minute(40_000, 10_000, 10) == -3_000
    assert ramp_rate_w_per_minute(0, 100, 3) == 33
    assert ramp_rate_w_per_minute(100, 0, 3) == -33


def test_curtailment_is_surplus_beyond_all_outlets() -> None:
    assert curtailment_forecast_wh(500_000, 250_000, 200_000) == 50_000
    assert curtailment_forecast_wh(400_000, 250_000, 200_000) == 0
    assert curtailment_forecast_wh(450_000, 250_000, 200_000) == 0


def test_confidence_interval_width_is_bound_spread() -> None:
    assert confidence_interval_width_wh(300_000, 450_000) == 150_000
    assert confidence_interval_width_wh(300_000, 300_000) == 0


def test_capacity_factor_unknown_for_zero_length_period() -> None:
    assert capacity_factor_bp(400_000, 100_000, 24) == 1_666
    assert capacity_factor_bp(400_000, 100_000, 0) is None
    assert capacity_factor_bp(2_400_000, 100_000, 24) == 10_000


def test_specific_yield_normalises_per_installed_kw() -> None:
    assert specific_yield_wh_per_kw(400_000, 100_000) == 4_000
    assert specific_yield_wh_per_kw(0, 100_000) == 0


def test_negative_forecast_inputs_are_refused() -> None:
    with pytest.raises(InputError):
        expected_yield_wh(0, 5_000, 8_000)
    with pytest.raises(InputError):
        forecast_error_bp(-1, 100_000)
    with pytest.raises(InputError):
        ramp_rate_w_per_minute(0, 100, 0)
    with pytest.raises(InputError):
        specific_yield_wh_per_kw(1_000, 0)


def test_out_of_range_forecast_ratios_are_refused() -> None:
    with pytest.raises(InputError):
        expected_yield_wh(100_000, 5_000, 10_001)
    with pytest.raises(InputError):
        p90_yield_wh(400_000, 10_001)
    with pytest.raises(InputError):
        cloud_cover_derated_yield_wh(100_000, 10_001, 8_000)
    with pytest.raises(InputError):
        cloud_cover_derated_yield_wh(100_000, 5_000, -1)


def test_inverted_interval_and_negative_bounds_are_refused() -> None:
    with pytest.raises(InputError):
        confidence_interval_width_wh(450_000, 300_000)
    with pytest.raises(InputError):
        day_ahead_export_estimate_wh(500_000, -1, 250_000)
    with pytest.raises(InputError):
        curtailment_forecast_wh(500_000, 250_000, -1)
    with pytest.raises(InputError):
        capacity_factor_bp(400_000, 100_000, -24)
