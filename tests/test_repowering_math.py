"""Exact-value and refusal tests for repowering arithmetic."""

from solarline.repowering_math import (
    capacity_increase_limit_w,
    decommissioning_salvage_cents,
    inverter_upsizing_headroom_w,
    module_replacement_economics_cents,
    permit_amendment_threshold_headroom_w,
    recycling_cost_cents,
    remaining_life_extension_value_cents,
    repowering_capex_per_w_cents,
    repowering_downtime_loss_cents,
    repowering_gain_bp,
    stranded_asset_write_down_cents,
    yield_uplift_payback_days,
)
from tests.conftest import refuses


def test_repowering_gain_signed_against_old_plant() -> None:
    assert repowering_gain_bp(400_000, 500_000) == 2_500
    assert repowering_gain_bp(400_000, 300_000) == -2_500
    assert repowering_gain_bp(0, 0) is None
    refuses(lambda: repowering_gain_bp(0, 500_000))


def test_module_replacement_net_over_remaining_term() -> None:
    args = (800_000, 1_000_000, 25, 10)
    assert module_replacement_economics_cents(*args, 40_000) == 10_000
    assert module_replacement_economics_cents(*args, 300_000) == -250_000
    refuses(lambda: module_replacement_economics_cents(*args[:3], 0, 0))


def test_inverter_headroom_over_array_plus_margin() -> None:
    assert inverter_upsizing_headroom_w(120_000, 100_000, 1_000) == 10_000
    assert inverter_upsizing_headroom_w(105_000, 100_000, 1_000) == -5_000
    assert inverter_upsizing_headroom_w(100_012, 100_001, 1) == 0
    refuses(lambda: inverter_upsizing_headroom_w(120_000, 0, 1_000))


def test_life_extension_value_signed() -> None:
    assert remaining_life_extension_value_cents(500_000, 5, 1_000_000) == 1_500_000
    assert remaining_life_extension_value_cents(-100_000, 5, 0) == -500_000
    refuses(lambda: remaining_life_extension_value_cents(500_000, 0, 0))


def test_decommissioning_salvage_net_of_removal() -> None:
    assert decommissioning_salvage_cents(1_000, 800, 500) == 300_000
    assert decommissioning_salvage_cents(1_000, 800, 1_000) == -200_000
    refuses(lambda: decommissioning_salvage_cents(-1, 800, 500))


def test_capex_per_watt_rounded_up() -> None:
    assert repowering_capex_per_w_cents(25_000_000, 500_000) == 50
    assert repowering_capex_per_w_cents(100, 3) == 34
    refuses(lambda: repowering_capex_per_w_cents(25_000_000, 0))


def test_yield_uplift_payback_in_days() -> None:
    assert yield_uplift_payback_days(365_000, 182_500) == 730
    assert yield_uplift_payback_days(0, 182_500) == 0
    assert yield_uplift_payback_days(1, 1) == 365
    refuses(lambda: yield_uplift_payback_days(365_000, 0))


def test_stranded_write_down_less_salvage_signed() -> None:
    assert stranded_asset_write_down_cents(1_000_000, 4_000, 150_000) == 250_000
    assert stranded_asset_write_down_cents(1_000_000, 4_000, 500_000) == -100_000
    refuses(lambda: stranded_asset_write_down_cents(1_000_000, 10_001, 0))


def test_permit_threshold_headroom_signed() -> None:
    assert permit_amendment_threshold_headroom_w(400_000, 440_000, 1_500) == 20_000
    assert permit_amendment_threshold_headroom_w(400_000, 480_000, 1_500) == -20_000
    refuses(lambda: permit_amendment_threshold_headroom_w(0, 440_000, 1_500))


def test_recycling_cost_by_mass_rounded_up() -> None:
    assert recycling_cost_cents(1_000, 20_000, 30) == 600_000
    assert recycling_cost_cents(1, 1, 1) == 1
    refuses(lambda: recycling_cost_cents(1_000, 0, 30))


def test_downtime_loss_values_lost_generation() -> None:
    assert repowering_downtime_loss_cents(2_000_000, 14, 25) == 700_000
    assert repowering_downtime_loss_cents(2_000_000, 0, 25) == 0
    refuses(lambda: repowering_downtime_loss_cents(2_000_000, -1, 25))


def test_capacity_increase_limit_distance_signed() -> None:
    assert capacity_increase_limit_w(400_000, 2_500, 480_000) == 20_000
    assert capacity_increase_limit_w(400_000, 2_500, 550_000) == -50_000
    refuses(lambda: capacity_increase_limit_w(400_000, 20_001, 480_000))


def test_unchanged_capacity_is_neutral() -> None:
    assert repowering_gain_bp(400_000, 400_000) == 0
    assert capacity_increase_limit_w(400_000, 2_500, 500_000) == 0
    assert inverter_upsizing_headroom_w(110_000, 100_000, 1_000) == 0


def test_no_uplift_still_costs_the_swap() -> None:
    assert module_replacement_economics_cents(800_000, 800_000, 25, 10, 90_000) == -90_000
    assert remaining_life_extension_value_cents(0, 5, 40_000) == -40_000
    assert repowering_downtime_loss_cents(0, 14, 25) == 0


def test_zero_counts_and_zero_capex() -> None:
    assert decommissioning_salvage_cents(0, 800, 500) == 0
    assert recycling_cost_cents(0, 20_000, 30) == 0
    assert repowering_capex_per_w_cents(0, 500_000) == 0


def test_shrinking_plant_gains_permit_headroom() -> None:
    assert permit_amendment_threshold_headroom_w(400_000, 360_000, 1_500) == 100_000
    assert stranded_asset_write_down_cents(1_000_000, 10_000, 0) == 1_000_000
    assert yield_uplift_payback_days(100, 365) == 100
