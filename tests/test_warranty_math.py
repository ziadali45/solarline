"""Exact-value tests for warranty cover arithmetic."""

from tests.conftest import refuses
from solarline.warranty_math import (
    claim_cover_remaining_cents,
    claim_rate_bp,
    cover_utilisation_bp,
    deductible_split_cents,
    expiry_risk_bp,
    extended_warranty_price_cents,
    failure_probability_bp_from_mtbf,
    pro_rata_refund_cents,
    replacement_cost_share_cents,
    reserve_per_site_cents,
    salvage_value_cents,
    warranty_accrual_cents,
)


def test_cover_remaining_and_utilisation() -> None:
    assert claim_cover_remaining_cents(100_000, 30_000) == 70_000
    assert claim_cover_remaining_cents(100_000, 105_000) == -5_000
    assert claim_cover_remaining_cents(0, 0) == 0
    assert cover_utilisation_bp(75_000, 100_000) == 7500
    assert cover_utilisation_bp(120_000, 100_000) == 12_000
    assert cover_utilisation_bp(0, 0) is None
    refuses(lambda: claim_cover_remaining_cents(-1, 0))
    refuses(lambda: cover_utilisation_bp(1, 0))
    refuses(lambda: cover_utilisation_bp(-1, 100))


def test_refunds_and_expiry_risk() -> None:
    assert pro_rata_refund_cents(120_000, 365, 73) == 96_000
    assert pro_rata_refund_cents(120_000, 365, 0) == 120_000
    assert pro_rata_refund_cents(120_000, 365, 365) == 0
    assert pro_rata_refund_cents(120_000, 365, 400) == 0
    assert pro_rata_refund_cents(100, 3, 1) == 66
    for days, expected in [(30, 6666), (45, 5000), (90, 0), (120, 0)]:
        assert expiry_risk_bp(days, 90) == expected
    assert expiry_risk_bp(0, 90) == 10_000
    assert expiry_risk_bp(-5, 90) == 10_000
    refuses(lambda: pro_rata_refund_cents(100, 0, 0))
    refuses(lambda: expiry_risk_bp(10, 0))
    refuses(lambda: expiry_risk_bp(-40_000, 90))


def test_claim_rate_and_reserve() -> None:
    assert claim_rate_bp(25, 1000) == 250
    assert claim_rate_bp(1000, 1000) == 10_000
    assert claim_rate_bp(0, 500) == 0
    assert claim_rate_bp(0, 0) is None
    assert reserve_per_site_cents(100_001, 4) == 25_001
    assert reserve_per_site_cents(100_000, 4) == 25_000
    assert reserve_per_site_cents(0, 0) is None
    refuses(lambda: claim_rate_bp(11, 10))
    refuses(lambda: reserve_per_site_cents(100, 0))
    refuses(lambda: reserve_per_site_cents(-100, 4))


def test_cost_splits() -> None:
    assert deductible_split_cents(50_000, 10_000) == (10_000, 40_000)
    assert deductible_split_cents(8_000, 10_000) == (8_000, 0)
    assert deductible_split_cents(0, 10_000) == (0, 0)
    assert replacement_cost_share_cents(100_001, 3333) == (33_330, 66_671)
    assert replacement_cost_share_cents(50_000, 10_000) == (50_000, 0)
    assert replacement_cost_share_cents(50_000, 0) == (0, 50_000)
    refuses(lambda: deductible_split_cents(-1, 10))
    refuses(lambda: replacement_cost_share_cents(100, 10_001))


def test_salvage_accrual_and_extension_price() -> None:
    assert salvage_value_cents(200_000, 1500, 5_000) == 25_000
    assert salvage_value_cents(100_000, 500, 10_000) == -5_000
    assert warranty_accrual_cents(1000, 250, 40_000) == 1_000_000
    assert warranty_accrual_cents(10, 100, 333) == 33
    assert warranty_accrual_cents(0, 250, 40_000) == 0
    assert extended_warranty_price_cents(1_000_000, 3, 200, 1000) == 66_000
    assert extended_warranty_price_cents(1_000_000, 1, 0, 1000) == 0
    refuses(lambda: salvage_value_cents(100, 10_001, 0))
    refuses(lambda: warranty_accrual_cents(-1, 250, 100))
    refuses(lambda: extended_warranty_price_cents(100, 0, 200, 0))


def test_failure_probability_from_mtbf() -> None:
    cases = {(3650, 365): 1000, (3650, 0): 0, (3650, 3650): 10_000}
    for (mtbf, horizon), expected in cases.items():
        assert failure_probability_bp_from_mtbf(mtbf, horizon) == expected
    assert failure_probability_bp_from_mtbf(365, 730) == 10_000
    assert failure_probability_bp_from_mtbf(1000, 1) == 10
    refuses(lambda: failure_probability_bp_from_mtbf(0, 365))
    refuses(lambda: failure_probability_bp_from_mtbf(365, -1))


def test_boundary_values_across_warranty() -> None:
    assert claim_cover_remaining_cents(1, 1) == 0
    assert pro_rata_refund_cents(0, 365, 100) == 0
    assert expiry_risk_bp(1, 3) == 6666
    assert claim_rate_bp(1, 3) == 3333
    assert reserve_per_site_cents(1, 3) == 1
    assert deductible_split_cents(10_000, 10_000) == (10_000, 0)
    assert salvage_value_cents(0, 5000, 0) == 0
    assert replacement_cost_share_cents(1, 1) == (0, 1)
    assert warranty_accrual_cents(1, 1, 1) == 0
    assert extended_warranty_price_cents(10_000, 2, 500, 0) == 1000
    assert cover_utilisation_bp(1, 3) == 3333
    refuses(lambda: claim_rate_bp(-1, 100))
    refuses(lambda: deductible_split_cents(100, -1))
    refuses(lambda: extended_warranty_price_cents(100, 1, -1, 0))
    refuses(lambda: salvage_value_cents(-100, 500, 0))
    refuses(lambda: cover_utilisation_bp(100, -1))
    refuses(lambda: warranty_accrual_cents(10, 10_001, 100))
