"""Cleaning economics and crew-planning tests with exact values."""

from solarline.cleaning_math import (
    break_even_days,
    cleaning_roi_bp,
    cleaning_window_minutes,
    cost_per_mw_cents,
    crew_productivity_panels_per_hour,
    detergent_dosing_ml,
    optimal_interval_days,
    panel_count_per_day,
    rain_reset_soiling_bp,
    soiling_recovery_bp,
    water_per_panel_ml,
    yield_gain_value_cents,
)
from tests.conftest import refuses


def test_soiling_recovery_and_rain_reset() -> None:
    assert soiling_recovery_bp(800, 200) == 7500
    assert soiling_recovery_bp(500, 500) == 0
    assert soiling_recovery_bp(200, 300) == -5000
    assert soiling_recovery_bp(0, 0) is None
    assert rain_reset_soiling_bp(600, 10, 40) == 200
    assert rain_reset_soiling_bp(600, 100, 40) == 0
    assert rain_reset_soiling_bp(600, 0, 40) == 600
    refuses(lambda: soiling_recovery_bp(10_001, 0))
    refuses(lambda: rain_reset_soiling_bp(600, -1, 40))


def test_roi_break_even_and_yield_value() -> None:
    assert cleaning_roi_bp(150_000, 100_000) == 5000
    assert cleaning_roi_bp(80_000, 100_000) == -2000
    assert cleaning_roi_bp(0, 0) is None
    assert break_even_days(100_001, 10_000) == 11
    assert break_even_days(100_000, 10_000) == 10
    assert break_even_days(0, 0) == 0
    assert break_even_days(100, 0) is None
    assert yield_gain_value_cents(1000, 500, 5, 20) == 5000
    assert yield_gain_value_cents(100, 10_000, 1, 10) == 1000
    refuses(lambda: cleaning_roi_bp(100, 0))
    refuses(lambda: break_even_days(-1, 100))
    refuses(lambda: yield_gain_value_cents(100, 10_001, 1, 10))


def test_water_and_detergent() -> None:
    assert water_per_panel_ml(10_001, 4) == 2501
    assert water_per_panel_ml(10_000, 4) == 2500
    assert water_per_panel_ml(0, 0) is None
    assert detergent_dosing_ml(500, 50) == 2500
    assert detergent_dosing_ml(0, 50) == 0
    assert detergent_dosing_ml(100, 10_000) == 100_000
    refuses(lambda: water_per_panel_ml(100, 0))
    refuses(lambda: detergent_dosing_ml(-1, 50))
    refuses(lambda: detergent_dosing_ml(100, 10_001))


def test_crew_productivity_and_daily_count() -> None:
    assert crew_productivity_panels_per_hour(480, 4, 240) == 30
    assert crew_productivity_panels_per_hour(100, 3, 60) == 33
    assert crew_productivity_panels_per_hour(0, 4, 240) == 0
    assert panel_count_per_day(4, 30, 480, 60) == 840
    assert panel_count_per_day(1, 10, 90, 30) == 10
    refuses(lambda: crew_productivity_panels_per_hour(10, 0, 60))
    refuses(lambda: panel_count_per_day(4, 30, 480, 480))
    refuses(lambda: panel_count_per_day(0, 30, 480, 60))


def test_interval_window_and_cost_per_mw() -> None:
    assert optimal_interval_days(25, 500) == 20
    assert optimal_interval_days(30, 500) == 17
    assert optimal_interval_days(25, 0) == 0
    assert cleaning_window_minutes(600, 60, 90) == 450
    assert cleaning_window_minutes(300, 200, 200) == -100
    assert cost_per_mw_cents(500_000, 2500) == 200_000
    assert cost_per_mw_cents(100_001, 3) == 33_333_666
    refuses(lambda: optimal_interval_days(0, 500))
    refuses(lambda: cleaning_window_minutes(-1, 0, 0))
    refuses(lambda: cost_per_mw_cents(100, 0))


def test_boundary_values_across_cleaning() -> None:
    assert soiling_recovery_bp(1000, 0) == 10_000
    assert cleaning_roi_bp(100_000, 100_000) == 0
    assert water_per_panel_ml(1, 3) == 1
    assert crew_productivity_panels_per_hour(1, 1, 60) == 1
    assert optimal_interval_days(500, 500) == 1
    assert cost_per_mw_cents(0, 1000) == 0
    assert rain_reset_soiling_bp(0, 10, 40) == 0
    assert cleaning_window_minutes(600, 0, 0) == 600
    assert detergent_dosing_ml(1, 10) == 1
    assert panel_count_per_day(2, 0, 480, 60) == 0
    assert yield_gain_value_cents(0, 500, 5, 20) == 0
    assert break_even_days(1, 100) == 1
    refuses(lambda: cleaning_roi_bp(-1, 100))
    refuses(lambda: crew_productivity_panels_per_hour(10, 1, 0))
    refuses(lambda: optimal_interval_days(25, 10_001))
    refuses(lambda: panel_count_per_day(4, 30, 480, -1))


def test_refusals_for_negative_inputs() -> None:
    refuses(lambda: soiling_recovery_bp(-1, 0))
    refuses(lambda: water_per_panel_ml(-1, 4))
    refuses(lambda: cost_per_mw_cents(-100, 1000))
    refuses(lambda: rain_reset_soiling_bp(600, 10, -1))
    refuses(lambda: cleaning_window_minutes(600, -1, 0))
    refuses(lambda: yield_gain_value_cents(100, 500, -1, 20))
    refuses(lambda: break_even_days(100, -1))
    refuses(lambda: crew_productivity_panels_per_hour(-1, 4, 60))
