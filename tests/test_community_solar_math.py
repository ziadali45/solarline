"""Exact-value and refusal tests for community solar arithmetic."""

from solarline.community_solar_math import (
    allocated_generation_wh,
    average_subscription_w,
    bill_credit_cents,
    churn_bp,
    credit_balance_wh,
    credit_remaining_after_expiry_wh,
    low_income_reserved_w,
    low_income_shortfall_w,
    net_benefit_cents,
    oversubscription_bp,
    savings_bp,
    subscription_fee_cents,
    subscription_share_bp,
    transfer_fee_cents,
    unsubscribed_capacity_w,
    waitlist_clearance_months,
)
from tests.conftest import refuses


def test_allocation_and_share_follow_subscribed_capacity() -> None:
    assert allocated_generation_wh(1_000_000, 250) == 25_000
    assert allocated_generation_wh(999, 3_333) == 332
    assert allocated_generation_wh(1_000_000, 0) == 0
    assert subscription_share_bp(5_000, 200_000) == 250
    assert subscription_share_bp(200_000, 200_000) == 10_000
    assert subscription_share_bp(0, 0) is None
    refuses(lambda: subscription_share_bp(200_001, 200_000))


def test_unsubscribed_capacity_is_signed() -> None:
    assert unsubscribed_capacity_w(200_000, 150_000) == 50_000
    assert unsubscribed_capacity_w(200_000, 200_000) == 0
    assert unsubscribed_capacity_w(200_000, 210_000) == -10_000
    refuses(lambda: unsubscribed_capacity_w(-1, 0))
    refuses(lambda: unsubscribed_capacity_w(200_000, -1))


def test_credit_fee_and_net_benefit() -> None:
    assert bill_credit_cents(25_000, 18) == 450
    assert bill_credit_cents(999, 18) == 17
    assert subscription_fee_cents(5_000, 1_200, 12) == 72_000
    assert subscription_fee_cents(333, 100, 1) == 33
    assert subscription_fee_cents(5_000, 1_200, 0) == 0
    assert net_benefit_cents(450, 300) == 150
    assert net_benefit_cents(200, 350) == -150
    refuses(lambda: bill_credit_cents(-1, 18))
    refuses(lambda: subscription_fee_cents(5_000, 1_200, -1))
    refuses(lambda: net_benefit_cents(450, -1))


def test_savings_may_exceed_the_bill() -> None:
    assert savings_bp(4_500, 15_000) == 3_000
    assert savings_bp(12_000, 10_000) == 12_000
    assert savings_bp(0, 0) is None
    refuses(lambda: savings_bp(1, 0))
    refuses(lambda: savings_bp(-1, 10_000))


def test_credit_balance_and_expiry() -> None:
    assert credit_balance_wh(25_000, 20_000) == 5_000
    assert credit_balance_wh(20_000, 25_000) == -5_000
    assert credit_remaining_after_expiry_wh(10_000, 2_500) == 7_500
    assert credit_remaining_after_expiry_wh(999, 3_333) == 666
    assert credit_remaining_after_expiry_wh(10_000, 10_000) == 0
    refuses(lambda: credit_balance_wh(-1, 0))
    refuses(lambda: credit_remaining_after_expiry_wh(10_000, 10_001))


def test_low_income_reserve_and_shortfall() -> None:
    assert low_income_reserved_w(200_000, 2_000) == 40_000
    assert low_income_reserved_w(999, 3_333) == 332
    assert low_income_shortfall_w(40_000, 25_000) == 15_000
    assert low_income_shortfall_w(40_000, 45_000) == -5_000
    refuses(lambda: low_income_reserved_w(200_000, -1))
    refuses(lambda: low_income_shortfall_w(40_000, -1))


def test_waitlist_clearance_rounds_up() -> None:
    assert waitlist_clearance_months(100, 30) == 4
    assert waitlist_clearance_months(90, 30) == 3
    assert waitlist_clearance_months(0, 0) == 0
    assert waitlist_clearance_months(10, 0) is None
    refuses(lambda: waitlist_clearance_months(-1, 30))
    refuses(lambda: waitlist_clearance_months(10, -1))


def test_churn_average_and_oversubscription() -> None:
    assert churn_bp(25, 1_000) == 250
    assert churn_bp(0, 0) is None
    refuses(lambda: churn_bp(11, 10))
    assert average_subscription_w(150_000, 300) == 500
    assert average_subscription_w(1_000, 3) == 333
    assert average_subscription_w(0, 0) is None
    refuses(lambda: average_subscription_w(100, 0))
    assert oversubscription_bp(210_000, 200_000) == 10_500
    assert oversubscription_bp(100_000, 200_000) == 5_000
    assert oversubscription_bp(0, 0) is None
    refuses(lambda: oversubscription_bp(100, 0))


def test_transfer_fee_combines_share_and_flat_fee() -> None:
    assert transfer_fee_cents(100_000, 500, 2_500) == 7_500
    assert transfer_fee_cents(999, 3_333, 0) == 332
    assert transfer_fee_cents(0, 500, 2_500) == 2_500
    refuses(lambda: transfer_fee_cents(100_000, 10_001, 0))
    refuses(lambda: transfer_fee_cents(-1, 500, 0))


def test_boundary_values_across_community_solar() -> None:
    assert allocated_generation_wh(1, 10_000) == 1
    assert bill_credit_cents(1_000, 1) == 1
    assert net_benefit_cents(0, 0) == 0
    assert savings_bp(1, 3) == 3_333
    assert waitlist_clearance_months(1, 3) == 1
    assert average_subscription_w(1, 3) == 0
    refuses(lambda: allocated_generation_wh(100, 10_001))
    refuses(lambda: churn_bp(-1, 100))
    refuses(lambda: oversubscription_bp(-1, 100))
