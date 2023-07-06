"""Exact-value and refusal tests for protection sizing arithmetic."""

import pytest

from solarline.errors import InputError
from solarline.protection_math import (
    arc_fault_energy_joules,
    breaker_size_a,
    combiner_box_loading_bp,
    conductor_ampacity_margin_bp,
    earth_fault_loop_impedance_limit_milliohms,
    fuse_coordination_ratio_bp,
    insulation_resistance_minimum_kiloohms,
    lightning_risk_index,
    polarity_test_expected_voltage_v,
    rcd_trip_threshold_adequate,
    string_fuse_count_needed,
    surge_arrester_rating_margin_bp,
)


def test_breaker_applies_continuous_factor_then_standard_ladder() -> None:
    assert breaker_size_a(16) == 20
    assert breaker_size_a(17) == 25
    assert breaker_size_a(4) == 6
    assert breaker_size_a(504) == 630


def test_conductor_margin_reports_overload_as_negative() -> None:
    assert conductor_ampacity_margin_bp(100, 80) == 2_000
    assert conductor_ampacity_margin_bp(80, 100) == -2_500
    assert conductor_ampacity_margin_bp(50, 50) == 0
    assert conductor_ampacity_margin_bp(50, 0) == 10_000


def test_earth_fault_loop_limit_uses_magnetic_trip_current() -> None:
    assert earth_fault_loop_impedance_limit_milliohms(230, 32, 5) == 1_437
    assert earth_fault_loop_impedance_limit_milliohms(400, 16, 10) == 2_500


def test_rcd_band_edges_are_inclusive() -> None:
    assert rcd_trip_threshold_adequate(30, 15) is True
    assert rcd_trip_threshold_adequate(30, 30) is True
    assert rcd_trip_threshold_adequate(30, 14) is False
    assert rcd_trip_threshold_adequate(30, 31) is False


def test_surge_arrester_margin_can_go_negative() -> None:
    assert surge_arrester_rating_margin_bp(600, 500) == 2_000
    assert surge_arrester_rating_margin_bp(450, 500) == -1_000
    assert surge_arrester_rating_margin_bp(500, 500) == 0


def test_fuse_coordination_ratio_is_relative_to_downstream() -> None:
    assert fuse_coordination_ratio_bp(63, 32) == 19_687
    assert fuse_coordination_ratio_bp(32, 32) == 10_000
    assert fuse_coordination_ratio_bp(16, 32) == 5_000


def test_arc_energy_integrates_clearing_time() -> None:
    assert arc_fault_energy_joules(400, 10, 500) == 2_000
    assert arc_fault_energy_joules(100, 3, 333) == 99


def test_insulation_floor_steps_at_voltage_bands() -> None:
    assert insulation_resistance_minimum_kiloohms(120) == 250
    assert insulation_resistance_minimum_kiloohms(121) == 500
    assert insulation_resistance_minimum_kiloohms(500) == 500
    assert insulation_resistance_minimum_kiloohms(501) == 1_000
    assert insulation_resistance_minimum_kiloohms(1_500) == 1_000


def test_polarity_expectation_applies_temperature_derate() -> None:
    assert polarity_test_expected_voltage_v(20, 40, 1_000) == 720
    assert polarity_test_expected_voltage_v(20, 40, 0) == 800
    assert polarity_test_expected_voltage_v(1, 40, 5_000) == 20


def test_string_fuses_only_when_backfeed_exceeds_module_rating() -> None:
    assert string_fuse_count_needed(3, 15, 10) == 3
    assert string_fuse_count_needed(2, 15, 10) == 0
    assert string_fuse_count_needed(3, 20, 10) == 0
    assert string_fuse_count_needed(1, 15, 10) == 0


def test_combiner_loading_above_rating_is_reported_not_capped() -> None:
    assert combiner_box_loading_bp(80, 100) == 8_000
    assert combiner_box_loading_bp(120, 100) == 12_000
    assert combiner_box_loading_bp(0, 100) == 0


def test_lightning_index_scales_with_each_exposure_factor() -> None:
    assert lightning_risk_index(40, 1_000, 10) == 40
    assert lightning_risk_index(0, 1_000, 10) == 0
    assert lightning_risk_index(80, 500, 20) == 80


def test_zero_and_negative_currents_are_refused() -> None:
    with pytest.raises(InputError):
        breaker_size_a(0)
    with pytest.raises(InputError):
        conductor_ampacity_margin_bp(0, 10)
    with pytest.raises(InputError):
        conductor_ampacity_margin_bp(100, -1)
    with pytest.raises(InputError):
        fuse_coordination_ratio_bp(63, 0)


def test_out_of_range_protection_inputs_are_refused() -> None:
    with pytest.raises(InputError):
        breaker_size_a(505)
    with pytest.raises(InputError):
        earth_fault_loop_impedance_limit_milliohms(230, 32, 21)
    with pytest.raises(InputError):
        rcd_trip_threshold_adequate(1_001, 500)
    with pytest.raises(InputError):
        insulation_resistance_minimum_kiloohms(1_501)
    with pytest.raises(InputError):
        polarity_test_expected_voltage_v(20, 40, 5_001)
    with pytest.raises(InputError):
        lightning_risk_index(1_001, 100, 10)
    with pytest.raises(InputError):
        lightning_risk_index(40, 100, 201)


def test_negative_voltages_and_durations_are_refused() -> None:
    with pytest.raises(InputError):
        surge_arrester_rating_margin_bp(-600, 500)
    with pytest.raises(InputError):
        arc_fault_energy_joules(400, 10, 0)
    with pytest.raises(InputError):
        combiner_box_loading_bp(-1, 100)
    with pytest.raises(InputError):
        string_fuse_count_needed(0, 15, 10)
