"""Exact-value, boundary and refusal tests for PPA arithmetic."""

import pytest

from solarline.ppa_math import (
    availability_guarantee_settlement_cents,
    credit_support_cents,
    deemed_energy_payment_cents,
    escalated_price_cents_per_kwh,
    floor_collar_settlement_cents,
    indexation_adjusted_cents,
    merchant_tail_value_cents,
    offtaker_concentration_bp,
    ppa_coverage_ratio_bp,
    ppa_revenue_cents,
    shortfall_ld_cents,
    termination_amount_cents,
)
from tests.conftest import refuses


@pytest.mark.parametrize(
    ("delivered_wh", "price", "expected"),
    [(1234567, 750, 925925), (1000000, 750, 750000), (0, 750, 0), (999, 750, 749)],
)
def test_ppa_revenue_floors(delivered_wh: int, price: int, expected: int) -> None:
    assert ppa_revenue_cents(delivered_wh, price) == expected


def test_escalated_price_compounds_from_year_two() -> None:
    assert escalated_price_cents_per_kwh(750, 250, 1) == 750
    assert escalated_price_cents_per_kwh(750, 250, 2) == 768
    assert escalated_price_cents_per_kwh(750, 250, 3) == 787
    refuses(lambda: escalated_price_cents_per_kwh(750, 250, 0))
    refuses(lambda: escalated_price_cents_per_kwh(750, 250, 51))


def test_shortfall_damages_price_only_the_gap() -> None:
    assert shortfall_ld_cents(1000000, 900000, 1200, 500000) == 120000
    assert shortfall_ld_cents(1000000, 1000000, 1200, 500000) == 0
    assert shortfall_ld_cents(1000000, 1100000, 1200, 500000) == 0


def test_shortfall_damages_stop_at_the_cap() -> None:
    assert shortfall_ld_cents(1000000, 100000, 1200, 500000) == 500000
    assert shortfall_ld_cents(1000000, 100000, 1200, 0) == 0
    refuses(lambda: shortfall_ld_cents(1000000, 100000, -1, 500000))


def test_availability_settlement_scales_with_penalty() -> None:
    # 200 bp short at twice one-for-one rebates 4% of the fee.
    assert availability_guarantee_settlement_cents(9900, 9700, 12000000, 20000) == 480000
    assert availability_guarantee_settlement_cents(9900, 9900, 12000000, 20000) == 0
    assert availability_guarantee_settlement_cents(9900, 9950, 12000000, 20000) == 0
    refuses(lambda: availability_guarantee_settlement_cents(9900, 9700, 1, 50001))


def test_merchant_tail_discounts_each_year_further() -> None:
    assert merchant_tail_value_cents(1500000000, 600, 3, 800) == 2319387285
    assert merchant_tail_value_cents(1500000000, 600, 0, 800) == 0
    assert merchant_tail_value_cents(1000000, 600, 2, 0) == 1200000
    refuses(lambda: merchant_tail_value_cents(1000000, 600, 51, 800))


def test_coverage_ratio_reports_over_contracting() -> None:
    assert ppa_coverage_ratio_bp(900000, 1000000) == 9000
    assert ppa_coverage_ratio_bp(1100000, 1000000) == 11000
    assert ppa_coverage_ratio_bp(500000, 0) is None
    refuses(lambda: ppa_coverage_ratio_bp(-1, 1000000))


def test_floor_collar_settlement_is_signed() -> None:
    assert floor_collar_settlement_cents(100000, 300, 500, 900) == 20000
    assert floor_collar_settlement_cents(100000, 700, 500, 900) == 0
    assert floor_collar_settlement_cents(100000, 1200, 500, 900) == -30000
    assert floor_collar_settlement_cents(100000, -200, 500, 900) == 70000


def test_floor_above_collar_is_refused() -> None:
    refuses(lambda: floor_collar_settlement_cents(100000, 700, 901, 900))
    refuses(lambda: floor_collar_settlement_cents(100000, 100001, 500, 900))


def test_indexation_adjustment_and_missing_base() -> None:
    assert indexation_adjusted_cents(100000, 250, 275) == 110000
    assert indexation_adjusted_cents(100001, 300, 200) == 66667
    assert indexation_adjusted_cents(100000, 0, 275) is None
    refuses(lambda: indexation_adjusted_cents(100000, 250, 0))


def test_deemed_energy_recognised_before_pricing() -> None:
    assert deemed_energy_payment_cents(100000, 750, 9000) == 67500
    assert deemed_energy_payment_cents(100000, 750, 10000) == 75000
    assert deemed_energy_payment_cents(100000, 750, 0) == 0
    refuses(lambda: deemed_energy_payment_cents(100000, 750, 10001))


def test_termination_makes_debt_whole_plus_margin() -> None:
    assert termination_amount_cents(5, 12000000, 6000, 30000000) == 66000000
    assert termination_amount_cents(0, 12000000, 6000, 30000000) == 30000000
    refuses(lambda: termination_amount_cents(51, 12000000, 6000, 0))


def test_credit_support_rounds_up_to_agreed_cover() -> None:
    assert credit_support_cents(1000001, 6, 5000) == 3000003
    assert credit_support_cents(1000000, 6, 10000) == 6000000
    refuses(lambda: credit_support_cents(1000000, 0, 5000))


def test_offtaker_concentration_share_of_book() -> None:
    assert offtaker_concentration_bp(600000, 1000000) == 6000
    assert offtaker_concentration_bp(0, 0) is None
    refuses(lambda: offtaker_concentration_bp(1000001, 1000000))
