"""Exact-value and refusal tests for building-integrated PV maths."""

from solarline.building_integrated_pv_math import (
    avoided_cladding_cost_cents,
    cost_premium_cents,
    daylight_saving_wh,
    effective_transmittance_bp,
    facade_annual_yield_wh,
    facade_capacity_w,
    facade_string_voltage_mv,
    facade_yield_per_dm2_wh,
    glazing_ratio_bp,
    net_facade_energy_wh,
    orientation_factor_bp,
    premium_per_watt_cents,
    thermal_gain_wh,
)
from tests.conftest import refuses


def test_facade_capacity_after_coverage() -> None:
    assert facade_capacity_w(5_000, 200, 8_000) == 8_000
    assert facade_capacity_w(3_333, 190, 7_777) == 4_925


def test_annual_yield_at_specific_yield() -> None:
    assert facade_annual_yield_wh(8_000, 900) == 7_200_000
    assert facade_annual_yield_wh(0, 900) == 0


def test_glazing_ratio_and_unknown() -> None:
    assert glazing_ratio_bp(2_000, 5_000) == 4_000
    assert glazing_ratio_bp(0, 0) is None


def test_daylight_saving_and_thermal_gain() -> None:
    assert daylight_saving_wh(40_000, 3_500) == 14_000
    assert daylight_saving_wh(39_999, 3_333) == 13_331
    assert thermal_gain_wh(2_000, 5_000, 6_000, 4_000) == 48_000


def test_frit_reduces_transmittance() -> None:
    assert effective_transmittance_bp(7_000, 3_000) == 4_900
    assert effective_transmittance_bp(7_000, 10_000) == 0


def test_avoided_cladding_cost_rounds_up() -> None:
    assert avoided_cladding_cost_cents(5_000, 12_000) == 600_000
    assert avoided_cladding_cost_cents(3_333, 12_001) == 399_994


def test_cost_premium_stays_signed() -> None:
    assert cost_premium_cents(900_000, 600_000) == 300_000
    assert cost_premium_cents(500_000, 600_000) == -100_000


def test_premium_per_watt_truncates_toward_zero() -> None:
    assert premium_per_watt_cents(900_000, 600_000, 8_000) == 37
    assert premium_per_watt_cents(500_001, 600_000, 8_000) == -12
    assert premium_per_watt_cents(900_000, 600_000, 0) is None


def test_yield_density_and_unknown() -> None:
    assert facade_yield_per_dm2_wh(7_200_000, 5_000) == 1_440
    assert facade_yield_per_dm2_wh(7_200_000, 0) is None


def test_orientation_factor_falls_from_south() -> None:
    assert orientation_factor_bp(0) == 10_000
    assert orientation_factor_bp(90) == 7_750
    assert orientation_factor_bp(-180) == 5_500


def test_net_facade_balance_and_string_voltage() -> None:
    assert net_facade_energy_wh(7_200_000, 14_000, 48_000) == 7_166_000
    assert net_facade_energy_wh(10_000, 0, 48_000) == -38_000
    assert facade_string_voltage_mv(20, 41_000, 1_000) == 902_000
    assert facade_string_voltage_mv(17, 39_500, 1_234) == 754_363


def test_glazing_beyond_facade_is_refused() -> None:
    refuses(lambda: glazing_ratio_bp(5_001, 5_000))
    refuses(lambda: thermal_gain_wh(5_001, 5_000, 6_000, 4_000))


def test_bp_azimuth_and_negative_inputs_are_refused() -> None:
    refuses(lambda: facade_capacity_w(5_000, 200, 10_001))
    refuses(lambda: facade_annual_yield_wh(8_000, 0))
    refuses(lambda: daylight_saving_wh(40_000, -1))
    refuses(lambda: orientation_factor_bp(181))
    refuses(lambda: orientation_factor_bp(-181))
    refuses(lambda: facade_string_voltage_mv(0, 41_000, 1_000))
    refuses(lambda: cost_premium_cents(-1, 600_000))


def test_zero_coverage_and_full_glazing_edges() -> None:
    assert facade_capacity_w(5_000, 200, 0) == 0
    assert glazing_ratio_bp(5_000, 5_000) == 10_000
    assert orientation_factor_bp(180) == 5_500
    assert net_facade_energy_wh(0, 0, 0) == 0
