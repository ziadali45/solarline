"""Exact-value and refusal tests for demand response arithmetic."""

from solarline.demand_response_math import (
    adjusted_baseline_wh,
    average_reduction_w,
    baseline_wh,
    capacity_payment_cents,
    committed_delivery_bp,
    creditable_curtailment_wh,
    curtailment_bp,
    curtailment_wh,
    event_energy_wh,
    incentive_cents,
    load_shift_value_cents,
    net_saving_wh,
    penalty_cents,
    rebound_wh,
    shortfall_wh,
)
from tests.conftest import refuses


def test_baseline_average_unknown_without_samples() -> None:
    assert baseline_wh(500000, 10) == 50000
    assert baseline_wh(500001, 10) == 50000
    assert baseline_wh(500000, 0) is None
    refuses(lambda: baseline_wh(500000, -1))


def test_adjusted_baseline_signed_adjustment() -> None:
    assert adjusted_baseline_wh(50000, 1000) == 55000
    assert adjusted_baseline_wh(50000, -2000) == 40000
    assert adjusted_baseline_wh(50000, -10000) == 0
    refuses(lambda: adjusted_baseline_wh(50000, 10001))
    refuses(lambda: adjusted_baseline_wh(50000, -10001))


def test_curtailment_is_signed() -> None:
    assert curtailment_wh(50000, 35000) == 15000
    assert curtailment_wh(50000, 50000) == 0
    assert curtailment_wh(50000, 55000) == -5000
    refuses(lambda: curtailment_wh(50000, -1))


def test_curtailment_share_of_baseline() -> None:
    assert curtailment_bp(50000, 35000) == 3000
    assert curtailment_bp(50000, 55000) == -1000
    assert curtailment_bp(0, 0) is None
    assert curtailment_bp(0, 5000) is None
    refuses(lambda: curtailment_bp(-1, 35000))


def test_incentive_pays_only_delivered_curtailment() -> None:
    assert incentive_cents(15000, 80) == 1200
    assert incentive_cents(12345, 33) == 407
    assert incentive_cents(0, 80) == 0
    refuses(lambda: incentive_cents(-5000, 80))


def test_shortfall_is_signed() -> None:
    assert shortfall_wh(20000, 15000) == 5000
    assert shortfall_wh(20000, 20000) == 0
    assert shortfall_wh(20000, 22000) == -2000
    refuses(lambda: shortfall_wh(-1, 15000))


def test_committed_delivery_reports_over_delivery() -> None:
    assert committed_delivery_bp(4500, 5000) == 9000
    assert committed_delivery_bp(5000, 5000) == 10000
    assert committed_delivery_bp(5500, 5000) == 11000
    assert committed_delivery_bp(0, 0) is None
    refuses(lambda: committed_delivery_bp(-1, 5000))


def test_event_energy_and_average_reduction() -> None:
    assert event_energy_wh(5000, 120) == 10000
    assert event_energy_wh(5000, 1) == 83
    refuses(lambda: event_energy_wh(5000, -1))
    assert average_reduction_w(10000, 120) == 5000
    assert average_reduction_w(10000, 90) == 6666
    refuses(lambda: average_reduction_w(10000, 0))


def test_creditable_curtailment_under_baseline_cap() -> None:
    assert creditable_curtailment_wh(50000, 35000, 9000) == 10000
    assert creditable_curtailment_wh(50000, 35000, 10000) == 15000
    assert creditable_curtailment_wh(50000, 46000, 9000) == -1000
    refuses(lambda: creditable_curtailment_wh(50000, 35000, 10001))


def test_rebound_is_signed() -> None:
    assert rebound_wh(58000, 50000) == 8000
    assert rebound_wh(50000, 50000) == 0
    assert rebound_wh(47000, 50000) == -3000
    refuses(lambda: rebound_wh(-1, 50000))


def test_net_saving_net_of_rebound() -> None:
    assert net_saving_wh(15000, 58000, 50000) == 7000
    assert net_saving_wh(8000, 58000, 50000) == 0
    assert net_saving_wh(5000, 58000, 50000) == -3000
    refuses(lambda: net_saving_wh(-1, 58000, 50000))


def test_capacity_payment_per_kw_month() -> None:
    assert capacity_payment_cents(500000, 400, 12) == 2400000
    assert capacity_payment_cents(0, 400, 12) == 0
    refuses(lambda: capacity_payment_cents(500000, 400, 0))


def test_penalty_under_contractual_cap() -> None:
    assert penalty_cents(5000, 100, 10000) == 500
    assert penalty_cents(5000, 100, 300) == 300
    assert penalty_cents(0, 100, 300) == 0
    refuses(lambda: penalty_cents(5000, 100, -1))


def test_load_shift_value_is_signed() -> None:
    assert load_shift_value_cents(20000, 40, 15) == 500
    assert load_shift_value_cents(20000, 15, 40) == -500
    assert load_shift_value_cents(20000, 25, 25) == 0
    refuses(lambda: load_shift_value_cents(-1, 40, 15))


def test_event_settlement_chain() -> None:
    # Baseline from samples, adjusted for a hot day, curtailed
    # against actual use, then paid at the event rate.
    base = baseline_wh(500000, 10)
    assert base == 50000
    adjusted = adjusted_baseline_wh(50000, 1000)
    curtailed = curtailment_wh(adjusted, 40000)
    assert curtailed == 15000
    assert incentive_cents(curtailed, 80) == 1200
    refuses(lambda: baseline_wh(-1, 10))
