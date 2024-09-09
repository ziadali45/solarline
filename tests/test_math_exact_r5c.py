"""Exact worked examples for subscription, warehouse and training."""

from solarline import subscription_math as subscription
from solarline import training_competency_math as training
from solarline import warehouse_throughput_math as warehouse


def test_subscription_worked_example() -> None:
    # A 150.00 monthly subscription billed for a full year.
    assert subscription.annual_subscription_cents(15_000, 12) == 180_000
    assert subscription.annual_subscription_cents(15_000, 7) == 105_000
    # Twenty years at the same payment with no escalator.
    assert subscription.total_contract_payments_cents(15_000, 0, 20) == 3_600_000
    # Three elapsed years leave seventeen years of payments.
    assert subscription.remaining_payments_cents(15_000, 0, 20, 3) == 3_060_000
    assert subscription.remaining_payments_cents(15_000, 0, 20, 20) == 0
    # A 300.00 deposit covers two monthly payments, stated in bp.
    assert subscription.deposit_cover_bp(30_000, 15_000) == 20_000
    assert subscription.deposit_cover_bp(30_000, 0) is None
    # Producing 900 kWh against a 1,000 kWh guarantee is a 10% shortfall.
    assert subscription.production_shortfall_bp(1_000_000, 900_000) == 1000
    assert subscription.production_shortfall_bp(1_000_000, 1_100_000) == -1000
    assert subscription.production_shortfall_bp(0, 900_000) is None


def test_warehouse_worked_example() -> None:
    assert warehouse.pick_accuracy_bp(995, 1000) == 9950
    assert warehouse.pick_accuracy_bp(0, 0) is None
    # A dock busy 360 of 480 available minutes.
    assert warehouse.dock_utilisation_bp(360, 480) == 7500
    # Twenty-five units lost from ten thousand handled.
    assert warehouse.shrinkage_bp(25, 10_000) == 25
    assert warehouse.throughput_gap_orders(1200, 1000) == 200
    assert warehouse.throughput_gap_orders(900, 1000) == -100
    # Five hundred pallets waiting, 125 put away a day.
    assert warehouse.putaway_backlog_days(500, 125) == 4
    # 990 of 1,000 expected units received.
    assert warehouse.receiving_discrepancy_bp(990, 1000) == 9900


def test_training_worked_example() -> None:
    assert training.pass_rate_bp(45, 50) == 9000
    assert training.pass_rate_bp(0, 0) is None
    assert training.qualified_share_bp(18, 24) == 7500
    assert training.skill_coverage_bp(7, 10) == 7000
    assert training.competency_gap_count(10, 7) == 3
    # Surplus competency stays signed rather than clamping to zero.
    assert training.competency_gap_count(10, 12) == -2
    # Twenty-five learners in sessions of ten need three sessions.
    assert training.sessions_needed(25, 10) == 3
    assert training.sessions_needed(20, 10) == 2
    assert training.coverage_gap_bp(7000, 9000) == -2000
