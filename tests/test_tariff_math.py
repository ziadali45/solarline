"""Exact-value and refusal tests for tariff arithmetic."""

from __future__ import annotations

import pytest

from solarline.errors import InputError
from solarline.tariff_math import (
    battery_arbitrage_margin_cents_per_cycle,
    bill_comparison_saving_bp,
    curtailed_export_wh,
    demand_charge_cents,
    export_limit_curtailment_value_cents,
    export_share_bp,
    feed_in_revenue_cents,
    import_cost_cents,
    minimum_bill_floor_cents,
    net_metering_balance_wh,
    net_metering_cost_cents,
    self_consumption_rate_bp,
    self_consumption_saving_cents,
    standing_charge_for_period_cents,
    tariff_escalation_year_price_cents,
    time_of_use_weighted_price_cents_per_kwh,
    total_bill_cents,
)


def test_import_cost_truncates_sub_cent() -> None:
    assert import_cost_cents(5000, 30) == 150
    assert import_cost_cents(1500, 33) == 49
    assert import_cost_cents(0, 30) == 0


def test_feed_in_revenue() -> None:
    assert feed_in_revenue_cents(4000, 8) == 32
    assert feed_in_revenue_cents(0, 8) == 0


def test_self_consumption_saving_is_the_spread() -> None:
    assert self_consumption_saving_cents(3000, 30, 8) == 66
    assert self_consumption_saving_cents(3000, 30, 30) == 0
    assert self_consumption_saving_cents(0, 30, 8) == 0


def test_net_metering_balance_is_signed() -> None:
    assert net_metering_balance_wh(5000, 3000) == 2000
    assert net_metering_balance_wh(3000, 5000) == -2000
    assert net_metering_balance_wh(3000, 3000) == 0


def test_net_metering_cost_credits_surplus() -> None:
    assert net_metering_cost_cents(5000, 3000, 30) == 60
    assert net_metering_cost_cents(3000, 5000, 30) == -60
    assert net_metering_cost_cents(0, 1500, 33) == -49


def test_time_of_use_weighted_price() -> None:
    assert time_of_use_weighted_price_cents_per_kwh(2000, 40, 6000, 20) == 25
    assert time_of_use_weighted_price_cents_per_kwh(1000, 40, 0, 20) == 40
    assert time_of_use_weighted_price_cents_per_kwh(0, 40, 0, 20) is None


def test_demand_charge() -> None:
    assert demand_charge_cents(7500, 1200) == 9000
    assert demand_charge_cents(0, 1200) == 0


def test_standing_charge_proration() -> None:
    assert standing_charge_for_period_cents(1500, 15, 30) == 750
    assert standing_charge_for_period_cents(3100, 31, 31) == 3100
    assert standing_charge_for_period_cents(0, 15, 30) == 0


def test_export_curtailment_and_its_value() -> None:
    assert curtailed_export_wh(8000, 5000) == 3000
    assert curtailed_export_wh(4000, 5000) == 0
    assert curtailed_export_wh(5000, 5000) == 0
    assert export_limit_curtailment_value_cents(3000, 8) == 24


def test_battery_arbitrage_margin_can_be_negative() -> None:
    assert battery_arbitrage_margin_cents_per_cycle(10000, 10, 35, 9000) == 215
    assert battery_arbitrage_margin_cents_per_cycle(10000, 30, 32, 8000) == -44


def test_tariff_escalation_compounds_by_year() -> None:
    assert tariff_escalation_year_price_cents(30, 500, 1) == 30
    assert tariff_escalation_year_price_cents(100, 500, 2) == 105
    assert tariff_escalation_year_price_cents(30, 1000, 3) == 36
    assert tariff_escalation_year_price_cents(30, 0, 10) == 30


def test_bill_comparison_saving_and_unknown() -> None:
    assert bill_comparison_saving_bp(20000, 15000) == 2500
    assert bill_comparison_saving_bp(10000, 10000) == 0
    assert bill_comparison_saving_bp(10000, 12500) == -2500
    assert bill_comparison_saving_bp(0, 100) is None


def test_minimum_bill_floor() -> None:
    assert minimum_bill_floor_cents(300, 500) == 500
    assert minimum_bill_floor_cents(800, 500) == 800
    assert minimum_bill_floor_cents(-200, 500) == 500
    assert minimum_bill_floor_cents(500, 500) == 500


def test_total_bill_combines_all_charges() -> None:
    assert total_bill_cents(5000, 30, 4000, 8, 1500, 500) == 1618
    assert total_bill_cents(1000, 30, 9000, 8, 100, 500) == 500


def test_generation_shares_and_unknown() -> None:
    assert self_consumption_rate_bp(3000, 10000) == 3000
    assert export_share_bp(7000, 10000) == 7000
    assert self_consumption_rate_bp(0, 0) is None
    assert export_share_bp(0, 0) is None


def test_negative_energy_and_prices_are_refused() -> None:
    with pytest.raises(InputError):
        import_cost_cents(-1, 30)
    with pytest.raises(InputError):
        feed_in_revenue_cents(4000, -8)
    with pytest.raises(InputError):
        demand_charge_cents(-7500, 1200)
    with pytest.raises(InputError):
        net_metering_balance_wh(5000, -1)


def test_saving_premise_failure_is_refused() -> None:
    with pytest.raises(InputError):
        self_consumption_saving_cents(3000, 8, 30)


def test_period_and_year_bounds_are_refused() -> None:
    with pytest.raises(InputError):
        standing_charge_for_period_cents(1500, 0, 30)
    with pytest.raises(InputError):
        standing_charge_for_period_cents(1500, 15, 27)
    with pytest.raises(InputError):
        standing_charge_for_period_cents(1500, 15, 32)
    with pytest.raises(InputError):
        tariff_escalation_year_price_cents(30, 500, 0)


def test_efficiency_and_share_bounds_are_refused() -> None:
    with pytest.raises(InputError):
        battery_arbitrage_margin_cents_per_cycle(10000, 10, 35, 0)
    with pytest.raises(InputError):
        battery_arbitrage_margin_cents_per_cycle(0, 10, 35, 9000)
    with pytest.raises(InputError):
        self_consumption_rate_bp(11000, 10000)
    with pytest.raises(InputError):
        export_share_bp(11000, 10000)
