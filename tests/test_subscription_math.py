"""Exact-value and refusal tests for subscription arithmetic."""

from __future__ import annotations

from solarline.subscription_math import (
    annual_subscription_cents,
    deposit_cover_bp,
    early_termination_charge_cents,
    effective_rate_cents_per_kwh,
    escalated_monthly_payment_cents,
    monthly_subscription_cents,
    prepaid_discount_cents,
    production_guarantee_credit_cents,
    production_shortfall_bp,
    remaining_payments_cents,
    subscription_buyout_price_cents,
    subscription_saving_cents,
    subscription_saving_share_bp,
    total_contract_payments_cents,
    transfer_fee_cents,
)
from tests.conftest import refuses


def test_monthly_and_annual_payments() -> None:
    assert monthly_subscription_cents(8_000, 150) == 1_200
    assert monthly_subscription_cents(7_500, 133) == 997
    assert monthly_subscription_cents(0, 150) == 0
    assert annual_subscription_cents(1_200, 12) == 14_400
    assert annual_subscription_cents(1_200, 7) == 8_400
    refuses(lambda: monthly_subscription_cents(-1, 150))
    refuses(lambda: annual_subscription_cents(1_200, 0))
    refuses(lambda: annual_subscription_cents(1_200, 13))


def test_escalator_compounds_by_year() -> None:
    assert escalated_monthly_payment_cents(10_000, 300, 1) == 10_000
    assert escalated_monthly_payment_cents(10_000, 300, 2) == 10_300
    assert escalated_monthly_payment_cents(10_000, 300, 3) == 10_609
    assert escalated_monthly_payment_cents(9_999, 1_000, 2) == 10_998
    assert escalated_monthly_payment_cents(10_000, 0, 20) == 10_000
    refuses(lambda: escalated_monthly_payment_cents(10_000, 300, 0))
    refuses(lambda: escalated_monthly_payment_cents(10_000, 300, 41))
    refuses(lambda: escalated_monthly_payment_cents(10_000, 10_001, 2))


def test_total_and_remaining_payments() -> None:
    assert total_contract_payments_cents(10_000, 0, 2) == 240_000
    assert total_contract_payments_cents(10_000, 1_000, 2) == 252_000
    assert remaining_payments_cents(10_000, 1_000, 3, 1) == 277_200
    assert remaining_payments_cents(10_000, 1_000, 3, 3) == 0
    assert remaining_payments_cents(10_000, 1_000, 3, 0) == 397_200
    refuses(lambda: total_contract_payments_cents(10_000, 0, 0))
    refuses(lambda: remaining_payments_cents(10_000, 0, 3, 4))
    refuses(lambda: remaining_payments_cents(10_000, 0, 3, -1))


def test_buyout_and_early_termination() -> None:
    assert subscription_buyout_price_cents(500_000, 2_000, 1_500) == 401_500
    assert subscription_buyout_price_cents(500_000, 10_000, 1_500) == 1_500
    assert subscription_buyout_price_cents(0, 0, 0) == 0
    assert early_termination_charge_cents(277_200, 2_500) == 69_300
    assert early_termination_charge_cents(277_200, 0) == 0
    refuses(lambda: subscription_buyout_price_cents(500_000, 10_001, 0))
    refuses(lambda: subscription_buyout_price_cents(500_000, 0, -1))
    refuses(lambda: early_termination_charge_cents(-1, 2_500))


def test_production_guarantee_credit_and_shortfall() -> None:
    assert production_guarantee_credit_cents(1_000_000, 900_000, 20) == 2_000
    assert production_guarantee_credit_cents(1_000_000, 1_000_000, 20) == 0
    assert production_guarantee_credit_cents(1_000_000, 1_100_000, 20) == 0
    assert production_shortfall_bp(1_000_000, 900_000) == 1_000
    assert production_shortfall_bp(1_000_000, 1_100_000) == -1_000
    assert production_shortfall_bp(3, 2) == 3_333
    assert production_shortfall_bp(3, 4) == -3_333
    assert production_shortfall_bp(0, 0) is None
    refuses(lambda: production_guarantee_credit_cents(-1, 0, 20))
    refuses(lambda: production_shortfall_bp(1_000, -1))


def test_effective_rate_and_saving() -> None:
    assert effective_rate_cents_per_kwh(12_000, 600_000) == 20
    assert effective_rate_cents_per_kwh(10_000, 300_000) == 33
    assert effective_rate_cents_per_kwh(12_000, 0) is None
    assert subscription_saving_cents(15_000, 12_000) == 3_000
    assert subscription_saving_cents(10_000, 12_000) == -2_000
    assert subscription_saving_share_bp(20_000, 15_000) == 2_500
    assert subscription_saving_share_bp(20_000, 25_000) == -2_500
    assert subscription_saving_share_bp(0, 12_000) is None
    refuses(lambda: effective_rate_cents_per_kwh(-1, 600_000))
    refuses(lambda: subscription_saving_cents(15_000, -1))


def test_prepaid_transfer_and_deposit() -> None:
    assert prepaid_discount_cents(100_000, 500) == 5_000
    assert prepaid_discount_cents(999, 333) == 33
    assert transfer_fee_cents(200_000, 100, 5_000) == 2_000
    assert transfer_fee_cents(200_000, 1_000, 5_000) == 5_000
    assert deposit_cover_bp(24_000, 12_000) == 20_000
    assert deposit_cover_bp(6_000, 12_000) == 5_000
    assert deposit_cover_bp(24_000, 0) is None
    refuses(lambda: prepaid_discount_cents(100_000, 10_001))
    refuses(lambda: transfer_fee_cents(200_000, 100, -1))
    refuses(lambda: deposit_cover_bp(-1, 12_000))


def test_zero_inputs_are_exact_not_refused() -> None:
    assert monthly_subscription_cents(8_000, 0) == 0
    assert annual_subscription_cents(0, 12) == 0
    assert escalated_monthly_payment_cents(0, 300, 10) == 0
    assert total_contract_payments_cents(0, 300, 20) == 0
    assert production_guarantee_credit_cents(0, 0, 20) == 0
    assert effective_rate_cents_per_kwh(0, 600_000) == 0
    assert subscription_saving_cents(0, 0) == 0
    assert prepaid_discount_cents(0, 500) == 0
    assert transfer_fee_cents(0, 100, 5_000) == 0
    assert deposit_cover_bp(0, 12_000) == 0
