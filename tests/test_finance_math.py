"""Quote totals, savings, payback and loan arithmetic."""

from solarline.finance_math import (
    annual_saving_cents,
    line_total_cents,
    loan_payment_cents,
    margin_bp,
    payback_months,
    price_per_watt_cents,
    quote_total_cents,
)


def test_quote_total_discount_then_tax() -> None:
    # 10000.00 less 10% = 9000.00, plus 20% tax = 10800.00.
    assert quote_total_cents(1_000_000, 1000, 2000) == 1_080_000
    assert quote_total_cents(999, 333, 0) == 966


def test_line_and_per_watt() -> None:
    assert line_total_cents(19, 12000) == 228000
    assert price_per_watt_cents(1_080_000, 10000) == 108


def test_annual_saving_split() -> None:
    saving = annual_saving_cents(8_000_000, 30, 3_610_000, 8)
    assert saving == 240000 + 28880


def test_payback_unknown_when_no_saving() -> None:
    assert payback_months(1_080_000, 268880) == 49
    assert payback_months(1_080_000, 0) is None


def test_loan_payment() -> None:
    assert loan_payment_cents(120000, 0, 12) == 10000
    payment = loan_payment_cents(1_000_000, 600, 60)
    assert 19300 < payment < 19400


def test_margin() -> None:
    assert margin_bp(10000, 7500) == 2500
    assert margin_bp(10000, 11000) == -1000
