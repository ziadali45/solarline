"""Exact-value and refusal tests for soiling and cleaning arithmetic."""

import pytest

from solarline.errors import InputError
from solarline.soiling_math import (
    bird_fouling_hotspot_loss_bp,
    cleaning_cost_per_panel_cents,
    cleaning_frequency_per_year,
    cleaning_recovery_wh,
    cleaning_water_litres,
    crew_cleaning_productivity_panels_per_day,
    net_cleaning_benefit_cents,
    optimal_cleaning_interval_days,
    pollen_season_loss_bp,
    rain_wash_recovery_bp,
    residual_soiling_after_cleaning_bp,
    soiling_loss_bp,
)


def test_soiling_accumulates_linearly_from_clean() -> None:
    assert soiling_loss_bp(30, 15) == 450
    assert soiling_loss_bp(0, 15) == 0
    assert soiling_loss_bp(100, 100) == 10_000


def test_cleaning_recovery_credits_only_restored_share() -> None:
    assert cleaning_recovery_wh(100_000, 450, 9_000) == 4_050
    assert cleaning_recovery_wh(50_000, 1_000, 10_000) == 5_000
    assert cleaning_recovery_wh(50_000, 1_000, 0) == 0


def test_cost_per_panel_rounds_up_to_whole_cents() -> None:
    assert cleaning_cost_per_panel_cents(10_001, 100) == 101
    assert cleaning_cost_per_panel_cents(10_000, 100) == 100
    assert cleaning_cost_per_panel_cents(0, 10) == 0


def test_optimal_interval_balances_loss_and_cleaning_cost() -> None:
    assert optimal_cleaning_interval_days(10_000, 20, 50_000) == 70
    assert optimal_cleaning_interval_days(5_000, 10, 25_000) == 100


def test_rain_recovery_saturates_with_rainfall() -> None:
    assert rain_wash_recovery_bp(100, 600) == 400
    assert rain_wash_recovery_bp(50, 600) == 300
    assert rain_wash_recovery_bp(0, 600) == 0


def test_pollen_uplift_multiplies_base_loss() -> None:
    assert pollen_season_loss_bp(400, 5_000) == 600
    assert pollen_season_loss_bp(400, 0) == 400
    assert pollen_season_loss_bp(0, 20_000) == 0


def test_bird_fouling_is_weighted_by_affected_share() -> None:
    assert bird_fouling_hotspot_loss_bp(5, 100, 8_000) == 400
    assert bird_fouling_hotspot_loss_bp(0, 100, 8_000) == 0
    assert bird_fouling_hotspot_loss_bp(100, 100, 8_000) == 8_000


def test_water_total_rounds_up_to_whole_litres() -> None:
    assert cleaning_water_litres(101, 15) == 152
    assert cleaning_water_litres(100, 20) == 200


def test_crew_productivity_scales_rate_by_people_and_shift() -> None:
    assert crew_cleaning_productivity_panels_per_day(4, 25, 8) == 80
    assert crew_cleaning_productivity_panels_per_day(1, 15, 8) == 12


def test_net_benefit_can_be_negative_when_wash_overpriced() -> None:
    assert net_cleaning_benefit_cents(500_000, 20, 3_000) == 7_000
    assert net_cleaning_benefit_cents(100_000, 10, 5_000) == -4_000
    assert net_cleaning_benefit_cents(0, 20, 0) == 0


def test_cleaning_frequency_counts_partial_final_interval() -> None:
    assert cleaning_frequency_per_year(30) == 13
    assert cleaning_frequency_per_year(365) == 1
    assert cleaning_frequency_per_year(7) == 53


def test_residual_soiling_survives_imperfect_cleaning() -> None:
    assert residual_soiling_after_cleaning_bp(600, 9_000) == 60
    assert residual_soiling_after_cleaning_bp(600, 10_000) == 0
    assert residual_soiling_after_cleaning_bp(600, 0) == 600


def test_negative_soiling_inputs_are_refused() -> None:
    with pytest.raises(InputError):
        soiling_loss_bp(-1, 15)
    with pytest.raises(InputError):
        cleaning_recovery_wh(-100, 450, 9_000)
    with pytest.raises(InputError):
        net_cleaning_benefit_cents(1_000, 20, -1)
    with pytest.raises(InputError):
        rain_wash_recovery_bp(-10, 600)


def test_out_of_range_soiling_inputs_are_refused() -> None:
    with pytest.raises(InputError):
        soiling_loss_bp(101, 100)
    with pytest.raises(InputError):
        soiling_loss_bp(10, 1_001)
    with pytest.raises(InputError):
        cleaning_recovery_wh(100_000, 450, 10_001)
    with pytest.raises(InputError):
        rain_wash_recovery_bp(2_001, 600)
    with pytest.raises(InputError):
        pollen_season_loss_bp(9_000, 20_000)
    with pytest.raises(InputError):
        bird_fouling_hotspot_loss_bp(101, 100, 8_000)
    with pytest.raises(InputError):
        cleaning_frequency_per_year(366)


def test_zero_denominators_and_impossible_crews_are_refused() -> None:
    with pytest.raises(InputError):
        cleaning_cost_per_panel_cents(1_000, 0)
    with pytest.raises(InputError):
        optimal_cleaning_interval_days(0, 20, 50_000)
    with pytest.raises(InputError):
        optimal_cleaning_interval_days(10_000, 0, 50_000)
    with pytest.raises(InputError):
        cleaning_water_litres(0, 15)
    with pytest.raises(InputError):
        crew_cleaning_productivity_panels_per_day(4, 25, 25)
    with pytest.raises(InputError):
        cleaning_frequency_per_year(0)
