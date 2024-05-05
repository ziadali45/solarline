"""Exact-value and refusal tests for tariff optimisation arithmetic."""

from solarline.tariff_optimisation_math import (
    battery_discharge_needed_wh,
    charge_energy_needed_wh,
    demand_charge_saving_cents,
    flexible_load_capacity_w,
    load_factor_bp,
    load_factor_improvement_bp,
    load_shift_saving_cents,
    net_peak_shaving_benefit_cents,
    offpeak_charging_cost_cents,
    payback_days,
    peak_energy_share_bp,
    peak_reduction_needed_w,
    shaved_peak_w,
    shiftable_load_wh,
    tariff_event_revenue_cents,
)
from tests.conftest import refuses


def test_shiftable_load_is_a_share_of_total() -> None:
    assert shiftable_load_wh(20_000, 3_000) == 6_000
    assert shiftable_load_wh(999, 3_333) == 332
    assert shiftable_load_wh(20_000, 0) == 0


def test_load_shift_saving_is_the_price_spread() -> None:
    assert load_shift_saving_cents(6_000, 40, 15) == 150
    assert load_shift_saving_cents(6_000, 40, 40) == 0
    assert load_shift_saving_cents(0, 40, 15) == 0


def test_peak_reduction_needed_is_signed_headroom() -> None:
    assert peak_reduction_needed_w(8_000, 6_000) == 2_000
    assert peak_reduction_needed_w(6_000, 8_000) == -2_000
    assert peak_reduction_needed_w(6_000, 6_000) == 0


def test_demand_charge_saving_priced_per_kw_shaved() -> None:
    assert demand_charge_saving_cents(2_000, 1_200) == 2_400
    assert demand_charge_saving_cents(1_500, 333) == 499
    assert demand_charge_saving_cents(0, 1_200) == 0


def test_shaved_peak() -> None:
    assert shaved_peak_w(8_000, 2_000) == 6_000
    assert shaved_peak_w(8_000, 8_000) == 0
    assert shaved_peak_w(8_000, 0) == 8_000


def test_battery_discharge_holds_target_through_window() -> None:
    assert battery_discharge_needed_wh(8_000, 6_000, 120) == 4_000
    assert battery_discharge_needed_wh(7_500, 6_000, 90) == 2_250
    assert battery_discharge_needed_wh(6_000, 6_000, 120) == 0


def test_charge_energy_rounds_up_for_round_trip_losses() -> None:
    assert charge_energy_needed_wh(4_000, 9_000) == 4_445
    assert charge_energy_needed_wh(4_000, 10_000) == 4_000
    assert charge_energy_needed_wh(0, 9_000) == 0


def test_offpeak_charging_cost_truncates_sub_cent() -> None:
    assert offpeak_charging_cost_cents(4_445, 15) == 66
    assert offpeak_charging_cost_cents(1_500, 33) == 49
    assert offpeak_charging_cost_cents(0, 15) == 0


def test_net_benefit_stays_signed_after_costs() -> None:
    assert net_peak_shaving_benefit_cents(2_400, 66, 100) == 2_234
    assert net_peak_shaving_benefit_cents(100, 66, 100) == -66
    assert net_peak_shaving_benefit_cents(166, 66, 100) == 0


def test_load_factor_and_unknown_without_peak() -> None:
    assert load_factor_bp(4_000, 8_000) == 5_000
    assert load_factor_bp(8_000, 8_000) == 10_000
    assert load_factor_bp(0, 0) is None


def test_load_factor_improvement_is_signed() -> None:
    assert load_factor_improvement_bp(5_000, 6_500) == 1_500
    assert load_factor_improvement_bp(6_500, 5_000) == -1_500
    assert load_factor_improvement_bp(5_000, 5_000) == 0


def test_peak_energy_share_and_unknown() -> None:
    assert peak_energy_share_bp(6_000, 20_000) == 3_000
    assert peak_energy_share_bp(20_000, 20_000) == 10_000
    assert peak_energy_share_bp(0, 0) is None


def test_payback_days_rounds_up() -> None:
    assert payback_days(100_000, 333) == 301
    assert payback_days(99_900, 333) == 300
    assert payback_days(0, 333) == 0


def test_flexible_load_capacity_at_availability() -> None:
    assert flexible_load_capacity_w(20, 500, 8_000) == 8_000
    assert flexible_load_capacity_w(20, 500, 10_000) == 10_000
    assert flexible_load_capacity_w(0, 500, 8_000) == 0


def test_tariff_event_revenue() -> None:
    assert tariff_event_revenue_cents(5_000, 50) == 250
    assert tariff_event_revenue_cents(1_500, 33) == 49
    assert tariff_event_revenue_cents(0, 50) == 0


def test_saving_premise_failure_is_refused() -> None:
    refuses(lambda: load_shift_saving_cents(6_000, 15, 40))


def test_shaving_past_the_peak_is_refused() -> None:
    refuses(lambda: shaved_peak_w(8_000, 8_001))
    refuses(lambda: battery_discharge_needed_wh(6_000, 8_000, 120))
    refuses(lambda: battery_discharge_needed_wh(8_000, 6_000, 0))


def test_efficiency_and_payback_bounds_are_refused() -> None:
    refuses(lambda: charge_energy_needed_wh(4_000, 0))
    refuses(lambda: charge_energy_needed_wh(4_000, 10_001))
    refuses(lambda: payback_days(100_000, 0))
    refuses(lambda: payback_days(100_000, -1))


def test_impossible_optimisation_inputs_are_refused() -> None:
    refuses(lambda: shiftable_load_wh(20_000, 10_001))
    refuses(lambda: load_factor_bp(8_001, 8_000))
    refuses(lambda: peak_energy_share_bp(20_001, 20_000))
    refuses(lambda: load_factor_improvement_bp(5_000, 10_001))
    refuses(lambda: flexible_load_capacity_w(20, 500, 10_001))
    refuses(lambda: demand_charge_saving_cents(-1, 1_200))
    refuses(lambda: tariff_event_revenue_cents(5_000, -1))
    refuses(lambda: net_peak_shaving_benefit_cents(2_400, -1, 100))
