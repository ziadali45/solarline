"""Exact-value and refusal tests for grid connection arithmetic."""

from solarline.grid_math import (
    anti_islanding_within_band,
    connection_capacity_remaining_w,
    curtailment_wh,
    export_limit_headroom_w,
    fault_level_headroom_a,
    phase_imbalance_bp,
    ramp_rate_w_per_minute,
    ramp_rate_within_limit,
    reactive_power_var,
    transformer_loading_bp,
    voltage_rise_mv,
)
from tests.conftest import refuses


def test_export_headroom_is_signed_so_breaches_stay_visible() -> None:
    assert export_limit_headroom_w(5_000, 3_200) == 1_800
    assert export_limit_headroom_w(5_000, 5_000) == 0
    assert export_limit_headroom_w(5_000, 5_600) == -600
    assert export_limit_headroom_w(0, 0) == 0


def test_curtailment_counts_only_excess_above_limit() -> None:
    assert curtailment_wh(8_000, 5_000, 90) == 4_500
    assert curtailment_wh(5_000, 5_000, 90) == 0
    assert curtailment_wh(4_000, 5_000, 90) == 0
    assert curtailment_wh(5_100, 5_000, 30) == 50
    assert curtailment_wh(8_000, 5_000, 0) == 0


def test_phase_imbalance_measured_against_mean_load() -> None:
    assert phase_imbalance_bp(3_000, 3_000, 3_000) == 0
    assert phase_imbalance_bp(4_000, 3_000, 2_000) == 6_666
    assert phase_imbalance_bp(6_000, 0, 0) == 30_000
    assert phase_imbalance_bp(0, 0, 0) is None


def test_voltage_rise_from_export_and_loop_impedance() -> None:
    assert voltage_rise_mv(5_000, 500, 230_000) == 10_869
    assert voltage_rise_mv(0, 500, 230_000) == 0
    assert voltage_rise_mv(5_000, 0, 230_000) == 0
    assert voltage_rise_mv(2_300, 1_000, 230_000) == 10_000


def test_transformer_loading_reports_overload_uncapped() -> None:
    assert transformer_loading_bp(80_000, 100_000) == 8_000
    assert transformer_loading_bp(100_000, 100_000) == 10_000
    assert transformer_loading_bp(120_000, 100_000) == 12_000
    assert transformer_loading_bp(0, 100_000) == 0
    assert transformer_loading_bp(5_000, 0) is None


def test_reactive_power_from_power_factor() -> None:
    assert reactive_power_var(10_000, 10_000) == 0
    assert reactive_power_var(8_000, 8_000) == 6_000
    assert reactive_power_var(10_000, 9_000) == 4_842
    assert reactive_power_var(0, 9_000) == 0
    assert reactive_power_var(10_000, 0) is None


def test_fault_level_headroom_is_signed() -> None:
    assert fault_level_headroom_a(10_000, 7_500) == 2_500
    assert fault_level_headroom_a(7_500, 7_500) == 0
    assert fault_level_headroom_a(6_000, 7_500) == -1_500


def test_connection_capacity_counts_reserved_watts() -> None:
    assert connection_capacity_remaining_w(100_000, 60_000, 25_000) == 15_000
    assert connection_capacity_remaining_w(100_000, 75_000, 25_000) == 0
    assert connection_capacity_remaining_w(100_000, 80_000, 30_000) == -10_000
    assert connection_capacity_remaining_w(100_000, 0, 0) == 100_000


def test_ramp_rate_rounds_up_and_ignores_direction() -> None:
    assert ramp_rate_w_per_minute(1_000, 5_500, 10) == 450
    assert ramp_rate_w_per_minute(5_500, 1_000, 7) == 643
    assert ramp_rate_w_per_minute(2_000, 2_000, 5) == 0
    assert ramp_rate_w_per_minute(1_000, 2_000, 0) is None


def test_ramp_limit_check_is_exact_at_the_boundary() -> None:
    assert ramp_rate_within_limit(1_000, 5_500, 10, 450) is True
    assert ramp_rate_within_limit(1_000, 5_501, 10, 450) is False
    assert ramp_rate_within_limit(5_500, 1_000, 10, 450) is True
    assert ramp_rate_within_limit(1_000, 1_000, 0, 0) is True
    assert ramp_rate_within_limit(1_000, 1_001, 0, 9_999) is False


def test_anti_islanding_band_edges_are_inclusive() -> None:
    band = (207_000, 253_000)
    assert anti_islanding_within_band(230_000, *band, 50_000, 49_500, 50_500)
    assert anti_islanding_within_band(207_000, *band, 49_500, 49_500, 50_500)
    assert anti_islanding_within_band(253_000, *band, 50_500, 49_500, 50_500)
    assert not anti_islanding_within_band(206_999, *band, 50_000, 49_500, 50_500)
    assert not anti_islanding_within_band(253_001, *band, 50_000, 49_500, 50_500)
    assert not anti_islanding_within_band(230_000, *band, 49_499, 49_500, 50_500)
    assert not anti_islanding_within_band(230_000, *band, 50_501, 49_500, 50_500)


def test_negative_grid_inputs_are_refused() -> None:
    refuses(lambda: export_limit_headroom_w(-5_000, 0))
    refuses(lambda: curtailment_wh(8_000, 5_000, -90))
    refuses(lambda: phase_imbalance_bp(3_000, -1, 3_000))
    refuses(lambda: transformer_loading_bp(-1, 100_000))
    refuses(lambda: fault_level_headroom_a(10_000, -1))
    refuses(lambda: connection_capacity_remaining_w(100_000, 0, -1))
    refuses(lambda: ramp_rate_w_per_minute(1_000, 2_000, -5))
    refuses(lambda: ramp_rate_within_limit(1_000, 2_000, 5, -1))


def test_impossible_grid_inputs_are_refused() -> None:
    refuses(lambda: voltage_rise_mv(5_000, 500, 0))
    refuses(lambda: reactive_power_var(10_000, 10_001))
    refuses(lambda: reactive_power_var(-10_000, 9_000))
    refuses(lambda: anti_islanding_within_band(230_000, 253_000, 207_000, 50_000, 49_500, 50_500))
    refuses(lambda: anti_islanding_within_band(230_000, 207_000, 253_000, 50_000, 50_500, 49_500))
    refuses(lambda: anti_islanding_within_band(-230_000, 207_000, 253_000, 50_000, 49_500, 50_500))
