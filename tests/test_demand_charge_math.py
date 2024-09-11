"""Exact-value and refusal tests for demand-charge arithmetic."""

from solarline.demand_charge_math import (
    apparent_power_va,
    battery_shaving_energy_wh,
    billed_demand_w,
    coincident_peak_contribution_w,
    cost_per_peak_kw_cents,
    demand_load_factor_bp,
    demand_share_of_bill_bp,
    monthly_demand_charge_cents,
    peak_after_shaving_w,
    power_factor_penalty_cents,
    ratchet_charge_cents,
    ratchet_demand_w,
    required_shaving_w,
    shaving_savings_cents,
)
from tests.conftest import refuses


def test_billed_demand_is_peak_or_contracted_floor() -> None:
    assert billed_demand_w(80_000, 50_000) == 80_000
    assert billed_demand_w(40_000, 50_000) == 50_000


def test_monthly_demand_charge_truncates() -> None:
    assert monthly_demand_charge_cents(80_000, 1_200) == 96_000
    assert monthly_demand_charge_cents(999, 1_200) == 1_198
    assert monthly_demand_charge_cents(0, 1_200) == 0


def test_ratchet_bills_the_larger_of_peak_and_lookback() -> None:
    assert ratchet_demand_w(60_000, 100_000, 8_000) == 80_000
    assert ratchet_demand_w(90_000, 100_000, 8_000) == 90_000
    assert ratchet_charge_cents(60_000, 100_000, 8_000, 1_200) == 96_000
    assert ratchet_charge_cents(90_000, 100_000, 8_000, 1_200) == 108_000


def test_apparent_power_rounds_up() -> None:
    assert apparent_power_va(80_000, 8_000) == 100_000
    assert apparent_power_va(999, 3_333) == 2_998
    assert apparent_power_va(80_000, 10_000) == 80_000


def test_power_factor_penalty_only_below_threshold() -> None:
    assert power_factor_penalty_cents(96_000, 8_000, 9_500) == 15_157
    assert power_factor_penalty_cents(96_000, 9_500, 9_500) == 0
    assert power_factor_penalty_cents(96_000, 10_000, 9_500) == 0


def test_peak_after_shaving_and_required_shaving() -> None:
    assert peak_after_shaving_w(100_000, 2_000) == 80_000
    assert peak_after_shaving_w(999, 3_333) == 666
    assert required_shaving_w(100_000, 80_000) == 20_000
    assert required_shaving_w(70_000, 80_000) == 0


def test_shaving_savings_signed_when_peak_grows() -> None:
    assert shaving_savings_cents(100_000, 80_000, 1_200) == 24_000
    assert shaving_savings_cents(80_000, 100_000, 1_200) == -24_000
    assert shaving_savings_cents(999, 0, 1_200) == 1_198
    assert shaving_savings_cents(0, 999, 1_200) == -1_198


def test_battery_shaving_energy_rounds_up_for_sizing() -> None:
    assert battery_shaving_energy_wh(20_000, 90) == 30_000
    assert battery_shaving_energy_wh(1_000, 7) == 117
    assert battery_shaving_energy_wh(20_000, 0) == 0


def test_load_factor_and_coincident_contribution() -> None:
    assert demand_load_factor_bp(40_000, 80_000) == 5_000
    assert demand_load_factor_bp(80_000, 80_000) == 10_000
    assert demand_load_factor_bp(0, 0) is None
    assert coincident_peak_contribution_w(80_000, 7_500) == 60_000


def test_demand_share_of_bill_and_cost_per_peak_kw() -> None:
    assert demand_share_of_bill_bp(96_000, 240_000) == 4_000
    assert demand_share_of_bill_bp(0, 0) is None
    assert cost_per_peak_kw_cents(96_000, 80_000) == 1_200
    assert cost_per_peak_kw_cents(100, 0) is None


def test_zero_power_factor_is_refused() -> None:
    refuses(lambda: apparent_power_va(80_000, 0))
    refuses(lambda: apparent_power_va(80_000, 10_001))
    refuses(lambda: power_factor_penalty_cents(96_000, 8_000, 0))
    refuses(lambda: power_factor_penalty_cents(96_000, 10_001, 9_500))


def test_shares_outside_bp_are_refused() -> None:
    refuses(lambda: ratchet_demand_w(60_000, 100_000, 10_001))
    refuses(lambda: ratchet_charge_cents(60_000, 100_000, -1, 1_200))
    refuses(lambda: peak_after_shaving_w(100_000, 10_001))
    refuses(lambda: coincident_peak_contribution_w(80_000, -1))
    refuses(lambda: demand_load_factor_bp(80_001, 80_000))
    refuses(lambda: demand_share_of_bill_bp(240_001, 240_000))


def test_negative_demand_rates_and_money_are_refused() -> None:
    refuses(lambda: billed_demand_w(-1, 50_000))
    refuses(lambda: monthly_demand_charge_cents(80_000, -1))
    refuses(lambda: required_shaving_w(-1, 80_000))
    refuses(lambda: shaving_savings_cents(100_000, -1, 1_200))
    refuses(lambda: battery_shaving_energy_wh(20_000, -1))
    refuses(lambda: cost_per_peak_kw_cents(-1, 80_000))
