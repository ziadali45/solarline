"""Tests for RMA turnaround, rates and unit economics."""

from solarline.rma_math import (
    approval_rate_bp,
    backlog_clearance_days,
    claim_ageing_bucket,
    closure_rate_bp,
    freight_per_unit_cents,
    manufacturer_recovery_rate_bp,
    repeat_return_rate_bp,
    replacement_lead_time_days,
    restock_fee_cents,
    rma_unit_economics_cents,
    shipping_cost_split_cents,
    turnaround_days,
)
from tests.conftest import refuses


def test_turnaround_and_lead_time() -> None:
    assert turnaround_days(10, 25) == 15
    assert turnaround_days(5, 5) == 0
    assert replacement_lead_time_days(3, 5, 2500) == 10
    assert replacement_lead_time_days(4, 6, 0) == 10
    assert replacement_lead_time_days(1, 1, 1) == 3
    assert replacement_lead_time_days(0, 0, 5000) == 0
    refuses(lambda: turnaround_days(25, 10))
    refuses(lambda: turnaround_days(-1, 10))
    refuses(lambda: replacement_lead_time_days(3, 5, 10_001))


def test_approval_recovery_and_repeat_rates() -> None:
    assert approval_rate_bp(90, 100) == 9000
    assert approval_rate_bp(0, 0) is None
    assert manufacturer_recovery_rate_bp(45_000, 60_000) == 7500
    assert manufacturer_recovery_rate_bp(0, 0) is None
    assert repeat_return_rate_bp(12, 200) == 600
    assert repeat_return_rate_bp(0, 0) is None
    refuses(lambda: approval_rate_bp(101, 100))
    refuses(lambda: manufacturer_recovery_rate_bp(61_000, 60_000))
    refuses(lambda: repeat_return_rate_bp(-1, 200))


def test_shipping_split_and_freight() -> None:
    assert shipping_cost_split_cents(100_001, 3333) == (33_331, 66_670)
    assert shipping_cost_split_cents(10_000, 0) == (0, 10_000)
    assert shipping_cost_split_cents(10_000, 10_000) == (10_000, 0)
    assert freight_per_unit_cents(100_001, 4) == 25_001
    assert freight_per_unit_cents(10_000, 4) == 2500
    assert freight_per_unit_cents(0, 0) is None
    refuses(lambda: shipping_cost_split_cents(100, -1))
    refuses(lambda: freight_per_unit_cents(100, 0))
    refuses(lambda: freight_per_unit_cents(-100, 4))


def test_restock_fee_and_unit_economics() -> None:
    assert restock_fee_cents(100_000, 1500, 8000) == 3000
    assert restock_fee_cents(100_000, 1500, 10_000) == 0
    assert restock_fee_cents(100_000, 1500, 0) == 15_000
    assert rma_unit_economics_cents(50_000, 5_000, 3_000, 40_000) == 2000
    assert rma_unit_economics_cents(10_000, 5_000, 3_000, 40_000) == -38_000
    assert rma_unit_economics_cents(0, 0, 0, 0) == 0
    refuses(lambda: restock_fee_cents(100, 1500, 10_001))
    refuses(lambda: rma_unit_economics_cents(100, -1, 0, 0))


def test_ageing_buckets() -> None:
    expected = {
        0: "current",
        7: "current",
        8: "watch",
        30: "watch",
        31: "stale",
        90: "stale",
        91: "critical",
        400: "critical",
    }
    for days, bucket in expected.items():
        assert claim_ageing_bucket(days) == bucket
    refuses(lambda: claim_ageing_bucket(-1))


def test_backlog_and_closure() -> None:
    assert backlog_clearance_days(101, 20) == 6
    assert backlog_clearance_days(100, 20) == 5
    assert backlog_clearance_days(0, 0) == 0
    assert backlog_clearance_days(10, 0) is None
    assert closure_rate_bp(120, 100) == 12_000
    assert closure_rate_bp(80, 100) == 8000
    assert closure_rate_bp(5, 0) is None
    assert closure_rate_bp(0, 0) is None
    refuses(lambda: backlog_clearance_days(-1, 20))
    refuses(lambda: closure_rate_bp(10, -1))


def test_boundary_values_across_rma() -> None:
    assert turnaround_days(0, 1) == 1
    assert approval_rate_bp(1, 3) == 3333
    assert shipping_cost_split_cents(1, 1) == (1, 0)
    assert restock_fee_cents(0, 1500, 0) == 0
    assert replacement_lead_time_days(10, 0, 1000) == 11
    assert claim_ageing_bucket(2) == "current"
    assert manufacturer_recovery_rate_bp(1, 3) == 3333
    assert backlog_clearance_days(1, 100) == 1
    assert rma_unit_economics_cents(100, 100, 0, 0) == 0
    assert repeat_return_rate_bp(1, 3) == 3333
    assert closure_rate_bp(1, 3) == 3333
    assert freight_per_unit_cents(1, 3) == 1
    refuses(lambda: approval_rate_bp(-1, 100))
    refuses(lambda: restock_fee_cents(-100, 1500, 0))
    refuses(lambda: shipping_cost_split_cents(-100, 5000))
