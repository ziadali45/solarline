"""Exact-value and refusal tests for degradation arithmetic."""

from solarline.degradation_math import (
    battery_capacity_fade_bp,
    battery_remaining_capacity_wh,
    degradation_adjusted_lifetime_yield_wh,
    degradation_shortfall_bp,
    end_of_life_year,
    first_year_remaining_bp,
    light_induced_degradation_bp,
    linear_degradation_bp,
    remaining_capacity_bp,
    remaining_capacity_w,
    replacement_year,
    temperature_accelerated_degradation_bp,
    warranty_output_floor_met,
)
from tests.conftest import refuses


def test_linear_degradation_accumulates_and_caps_at_total_loss() -> None:
    assert linear_degradation_bp(50, 10) == 500
    assert linear_degradation_bp(50, 0) == 0
    assert linear_degradation_bp(500, 20) == 10_000
    assert linear_degradation_bp(500, 25) == 10_000
    assert linear_degradation_bp(0, 30) == 0


def test_remaining_capacity_is_the_complement_of_degradation() -> None:
    assert remaining_capacity_bp(50, 10) == 9_500
    assert remaining_capacity_bp(50, 0) == 10_000
    assert remaining_capacity_bp(1_000, 15) == 0


def test_remaining_watts_scale_the_nameplate() -> None:
    assert remaining_capacity_w(10_000, 50, 10) == 9_500
    assert remaining_capacity_w(400, 100, 5) == 380
    assert remaining_capacity_w(400, 0, 25) == 400
    assert remaining_capacity_w(400, 1_000, 10) == 0


def test_warranty_floor_passes_exactly_on_the_boundary() -> None:
    assert warranty_output_floor_met(10_000, 8_000, 8_000) is True
    assert warranty_output_floor_met(10_000, 7_999, 8_000) is False
    assert warranty_output_floor_met(10_000, 10_000, 10_000) is True
    assert warranty_output_floor_met(10_000, 0, 0) is True


def test_heat_accelerates_ageing_above_the_reference() -> None:
    assert temperature_accelerated_degradation_bp(50, 25) == 50
    assert temperature_accelerated_degradation_bp(50, 20) == 50
    assert temperature_accelerated_degradation_bp(50, 35) == 100
    assert temperature_accelerated_degradation_bp(50, 45) == 150
    assert temperature_accelerated_degradation_bp(5_000, 120) == 10_000


def test_battery_fade_tracks_cycles_against_the_rating() -> None:
    assert battery_capacity_fade_bp(1_500, 3_000, 2_000) == 1_000
    assert battery_capacity_fade_bp(3_000, 3_000, 2_000) == 2_000
    assert battery_capacity_fade_bp(0, 3_000, 2_000) == 0
    assert battery_capacity_fade_bp(30_000, 3_000, 2_000) == 10_000


def test_battery_fade_is_unknown_without_a_cycle_rating() -> None:
    assert battery_capacity_fade_bp(100, 0, 2_000) is None
    assert battery_remaining_capacity_wh(10_000, 100, 0, 2_000) is None


def test_battery_remaining_capacity_follows_the_fade() -> None:
    assert battery_remaining_capacity_wh(10_000, 1_500, 3_000, 2_000) == 9_000
    assert battery_remaining_capacity_wh(10_000, 3_000, 3_000, 2_000) == 8_000
    assert battery_remaining_capacity_wh(10_000, 0, 3_000, 2_000) == 10_000


def test_end_of_life_year_rounds_up_to_the_threshold() -> None:
    assert end_of_life_year(2026, 50, 2_000) == 2066
    assert end_of_life_year(2026, 60, 2_000) == 2060
    assert end_of_life_year(2026, 10_000, 10_000) == 2027


def test_end_of_life_never_arrives_at_a_zero_rate() -> None:
    assert end_of_life_year(2026, 0, 2_000) is None


def test_replacement_year_needs_output_strictly_below_the_floor() -> None:
    # At 50 bp a year the panel sits exactly on the 8_000 bp floor
    # after 40 years and only falls below it in year 41.
    assert replacement_year(2026, 50, 8_000, 50) == 2067
    assert replacement_year(2026, 100, 8_000, 50) == 2047
    assert replacement_year(2026, 50, 10_000, 50) == 2026


def test_replacement_beyond_the_horizon_is_unknown() -> None:
    assert replacement_year(2026, 50, 8_000, 30) is None
    assert replacement_year(2026, 50, 8_000, 41) == 2067
    assert replacement_year(2026, 0, 8_000, 50) is None


def test_lifetime_yield_degrades_year_by_year() -> None:
    assert degradation_adjusted_lifetime_yield_wh(100_000, 100, 3) == 297_000
    assert degradation_adjusted_lifetime_yield_wh(100_000, 0, 5) == 500_000
    assert degradation_adjusted_lifetime_yield_wh(100_000, 100, 0) == 0
    assert degradation_adjusted_lifetime_yield_wh(100_000, 10_000, 3) == 100_000


def test_light_induced_degradation_accrues_until_stable() -> None:
    assert light_induced_degradation_bp(200, 15, 30) == 100
    assert light_induced_degradation_bp(200, 30, 30) == 200
    assert light_induced_degradation_bp(200, 60, 30) == 200
    assert light_induced_degradation_bp(200, 0, 30) == 0
    assert light_induced_degradation_bp(200, 15, 0) is None


def test_first_year_losses_compound_rather_than_add() -> None:
    assert first_year_remaining_bp(200, 50) == 9_751
    assert first_year_remaining_bp(0, 0) == 10_000
    assert first_year_remaining_bp(10_000, 50) == 0


def test_shortfall_counts_only_excess_degradation() -> None:
    assert degradation_shortfall_bp(9_000, 9_500) == 500
    assert degradation_shortfall_bp(9_500, 9_500) == 0
    assert degradation_shortfall_bp(9_600, 9_500) == 0


def test_out_of_band_rates_and_years_are_refused() -> None:
    refuses(lambda: linear_degradation_bp(10_001, 10))
    refuses(lambda: linear_degradation_bp(50, -1))
    refuses(lambda: remaining_capacity_w(0, 50, 10))
    refuses(lambda: battery_capacity_fade_bp(-1, 3_000, 2_000))
    refuses(lambda: light_induced_degradation_bp(200, -1, 30))


def test_impossible_degradation_inputs_are_refused() -> None:
    refuses(lambda: warranty_output_floor_met(10_000, 10_001, 8_000))
    refuses(lambda: warranty_output_floor_met(10_000, 8_000, 10_001))
    refuses(lambda: temperature_accelerated_degradation_bp(50, 121))
    refuses(lambda: temperature_accelerated_degradation_bp(50, -41))
    refuses(lambda: end_of_life_year(2026, 50, 0))
    refuses(lambda: end_of_life_year(0, 50, 2_000))
    refuses(lambda: replacement_year(2026, 50, 8_000, -1))
    refuses(lambda: degradation_shortfall_bp(9_000, 10_001))
