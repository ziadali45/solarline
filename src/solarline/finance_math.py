"""Commercial arithmetic: quote totals, payback and loan figures.

All money is integer cents. Discount and tax apply in basis points
with truncation toward zero at each stated step, matching the order
printed on a proposal: subtotal, less discount, plus tax.
"""

from __future__ import annotations

from fractions import Fraction

from solarline import validation
from solarline.errors import InputError


def _bp_of(amount_cents: int, rate_bp: int) -> int:
    if not 0 <= rate_bp <= 10000:
        raise InputError("bad_value", "rate_bp must be between 0 and 10000")
    return amount_cents * rate_bp // 10000


def quote_total_cents(subtotal_cents: int, discount_bp: int, tax_bp: int) -> int:
    validation.require_non_negative("subtotal_cents", subtotal_cents)
    discounted = subtotal_cents - _bp_of(subtotal_cents, discount_bp)
    return discounted + _bp_of(discounted, tax_bp)


def line_total_cents(quantity: int, unit_price_cents: int) -> int:
    validation.require_positive("quantity", quantity)
    validation.require_non_negative("unit_price_cents", unit_price_cents)
    return quantity * unit_price_cents


def price_per_watt_cents(total_cents: int, capacity_w: int) -> int:
    validation.require_non_negative("total_cents", total_cents)
    validation.require_positive("capacity_w", capacity_w)
    return total_cents // capacity_w


def annual_saving_cents(
    self_consumed_wh: int,
    import_price_cents_per_kwh: int,
    exported_wh: int,
    export_price_cents_per_kwh: int,
) -> int:
    validation.require_non_negative("self_consumed_wh", self_consumed_wh)
    validation.require_non_negative("exported_wh", exported_wh)
    validation.require_non_negative("import_price", import_price_cents_per_kwh)
    validation.require_non_negative("export_price", export_price_cents_per_kwh)
    return (
        self_consumed_wh * import_price_cents_per_kwh // 1000
        + exported_wh * export_price_cents_per_kwh // 1000
    )


def payback_months(total_cents: int, annual_saving: int) -> int | None:
    """Whole months to recover cost; None when saving never recovers it."""
    validation.require_non_negative("total_cents", total_cents)
    validation.require_non_negative("annual_saving", annual_saving)
    if annual_saving == 0:
        return None
    return -(-(total_cents * 12) // annual_saving)


def loan_payment_cents(principal_cents: int, annual_rate_bp: int, months: int) -> int:
    """Level monthly payment by the annuity formula, in whole cents."""
    validation.require_non_negative("principal_cents", principal_cents)
    validation.require_non_negative("annual_rate_bp", annual_rate_bp)
    validation.require_positive("months", months)
    if annual_rate_bp == 0:
        return -(-principal_cents // months)
    monthly = Fraction(annual_rate_bp, 10000 * 12)
    factor = (1 + monthly) ** months
    payment = principal_cents * monthly * factor / (factor - 1)
    return (payment.numerator * 2 + payment.denominator) // (2 * payment.denominator)


def margin_bp(price_cents: int, cost_cents: int) -> int:
    validation.require_positive("price_cents", price_cents)
    validation.require_non_negative("cost_cents", cost_cents)
    return (price_cents - cost_cents) * 10000 // price_cents
