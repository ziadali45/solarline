"""Procurement and inventory arithmetic for solar PV supply chains.

Money is integer cents, rates are integer basis points (bp) and stock
is whole units.  A rate whose denominator is absent returns ``None``.
Stated models are spelled out in each docstring; nothing is clamped
silently and no float ever enters a calculation.
"""

from math import isqrt

from solarline import validation
from solarline.errors import InputError

__all__ = [
    "bulk_discount_bp_for_quantity",
    "economic_order_quantity_units",
    "landed_cost_cents",
    "lead_time_buffer_days",
    "minimum_order_shortfall_units",
    "payment_terms_discount_value_cents",
    "purchase_price_variance_cents",
    "reorder_point_units",
    "spare_ratio_bp",
    "stockout_risk_bp",
    "supplier_score_bp",
    "warranty_claim_rate_bp",
]


def landed_cost_cents(
    unit_price_cents: int,
    quantity_units: int,
    freight_cents: int,
    duty_bp: int,
) -> int:
    """Total landed cost: goods plus freight, with duty on the sum.

    Duty is charged on goods and freight together and truncated to
    whole cents, matching how the invoice total is settled.
    """
    validation.require_non_negative("unit_price_cents", unit_price_cents)
    validation.require_positive("quantity_units", quantity_units)
    validation.require_non_negative("freight_cents", freight_cents)
    validation.require_bp("duty_bp", duty_bp)
    dutiable_cents = unit_price_cents * quantity_units + freight_cents
    return dutiable_cents + dutiable_cents * duty_bp // 10_000


def bulk_discount_bp_for_quantity(quantity_units: int) -> int:
    """Discount tier earned by an order quantity, in bp.

    Stated tiers: 50 units earn 250 bp, 100 earn 500 bp, 500 earn
    750 bp and 1000 or more earn 1000 bp; smaller orders earn nothing.
    """
    validation.require_non_negative("quantity_units", quantity_units)
    if quantity_units >= 1000:
        return 1000
    if quantity_units >= 500:
        return 750
    if quantity_units >= 100:
        return 500
    if quantity_units >= 50:
        return 250
    return 0


def lead_time_buffer_days(lead_time_days: int, variability_bp: int) -> int:
    """Safety days added to a lead time for supplier variability.

    The buffer is the variability share of the lead time rounded up,
    because a part-day of cover still means ordering a day earlier.
    """
    validation.require_non_negative("lead_time_days", lead_time_days)
    validation.require_bp("variability_bp", variability_bp)
    return -(-lead_time_days * variability_bp // 10_000)


def reorder_point_units(
    daily_usage_units: int,
    lead_time_days: int,
    safety_stock_units: int,
) -> int:
    """Stock level that triggers a reorder before the shelf empties.

    Usage over the whole lead time must be on hand when the order is
    placed, plus the safety stock held against a late delivery.
    """
    validation.require_non_negative("daily_usage_units", daily_usage_units)
    validation.require_non_negative("lead_time_days", lead_time_days)
    validation.require_non_negative("safety_stock_units", safety_stock_units)
    return daily_usage_units * lead_time_days + safety_stock_units


def economic_order_quantity_units(
    annual_demand_units: int,
    order_cost_cents: int,
    holding_cost_cents_per_unit_year: int,
) -> int:
    """Classic EOQ from the integer square root of 2DS over H.

    Demand, per-order cost and per-unit holding cost follow the stated
    model exactly; the root is floored to whole units with ``isqrt``,
    so a tiny demand can legitimately yield zero.
    """
    validation.require_positive("annual_demand_units", annual_demand_units)
    validation.require_positive("order_cost_cents", order_cost_cents)
    validation.require_positive(
        "holding_cost_cents_per_unit_year",
        holding_cost_cents_per_unit_year,
    )
    numerator = 2 * annual_demand_units * order_cost_cents
    return isqrt(numerator // holding_cost_cents_per_unit_year)


def supplier_score_bp(
    quality_bp: int,
    delivery_bp: int,
    price_bp: int,
    quality_weight_bp: int,
    delivery_weight_bp: int,
    price_weight_bp: int,
) -> int:
    """Weighted supplier score across quality, delivery and price.

    The three weights must sum to exactly 10_000 bp; a weighting that
    does not is refused rather than normalised behind the caller's back.
    """
    validation.require_bp("quality_bp", quality_bp)
    validation.require_bp("delivery_bp", delivery_bp)
    validation.require_bp("price_bp", price_bp)
    validation.require_bp("quality_weight_bp", quality_weight_bp)
    validation.require_bp("delivery_weight_bp", delivery_weight_bp)
    validation.require_bp("price_weight_bp", price_weight_bp)
    total_weight_bp = quality_weight_bp + delivery_weight_bp + price_weight_bp
    if total_weight_bp != 10_000:
        raise InputError("bad_value", "supplier weights must sum to 10000 bp")
    weighted = (
        quality_bp * quality_weight_bp
        + delivery_bp * delivery_weight_bp
        + price_bp * price_weight_bp
    )
    return weighted // 10_000


def warranty_claim_rate_bp(claims: int, units_sold: int) -> int | None:
    """Warranty claims per unit sold, in bp.

    Repeat claims on one unit can push the rate past 10_000 bp, which
    is reported as-is; no units sold leaves the rate unknown.
    """
    validation.require_non_negative("claims", claims)
    validation.require_non_negative("units_sold", units_sold)
    if units_sold == 0:
        if claims > 0:
            raise InputError("bad_value", "claims given without units sold")
        return None
    return claims * 10_000 // units_sold


def spare_ratio_bp(spare_units: int, installed_units: int) -> int | None:
    """Spare units held per installed unit, in bp.

    Holding more spares than installed units exceeds 10_000 bp and is
    allowed for critical parts; nothing installed makes it unknown.
    """
    validation.require_non_negative("spare_units", spare_units)
    validation.require_non_negative("installed_units", installed_units)
    if installed_units == 0:
        if spare_units > 0:
            raise InputError("bad_value", "spare_units given without installed units")
        return None
    return spare_units * 10_000 // installed_units


def stockout_risk_bp(days_of_stock: int, lead_time_days: int) -> int:
    """Stockout risk under a stated linear cover model, in bp.

    Cover of twice the lead time or more carries no risk; risk then
    rises linearly to 10_000 bp at zero days of stock.  A zero lead
    time replenishes instantly, so the risk is zero at any cover.
    """
    validation.require_non_negative("days_of_stock", days_of_stock)
    validation.require_non_negative("lead_time_days", lead_time_days)
    if lead_time_days == 0:
        return 0
    safe_cover_days = 2 * lead_time_days
    if days_of_stock >= safe_cover_days:
        return 0
    return (safe_cover_days - days_of_stock) * 10_000 // safe_cover_days


def purchase_price_variance_cents(
    actual_unit_price_cents: int,
    standard_unit_price_cents: int,
    quantity_units: int,
) -> int:
    """Signed variance of actual against standard unit price, in cents.

    Positive is adverse -- paid above standard -- and the per-unit
    difference is scaled by the quantity actually bought.
    """
    validation.require_non_negative("actual_unit_price_cents", actual_unit_price_cents)
    validation.require_non_negative("standard_unit_price_cents", standard_unit_price_cents)
    validation.require_positive("quantity_units", quantity_units)
    return (actual_unit_price_cents - standard_unit_price_cents) * quantity_units


def payment_terms_discount_value_cents(
    invoice_cents: int,
    discount_bp: int,
    payment_day: int,
    discount_deadline_day: int,
) -> int:
    """Value of an early-payment discount if the deadline is met.

    Paying on the deadline day still earns the discount; paying after
    it earns nothing, and the discount truncates to whole cents.
    """
    validation.require_non_negative("invoice_cents", invoice_cents)
    validation.require_bp("discount_bp", discount_bp)
    validation.require_non_negative("payment_day", payment_day)
    validation.require_non_negative("discount_deadline_day", discount_deadline_day)
    if payment_day > discount_deadline_day:
        return 0
    return invoice_cents * discount_bp // 10_000


def minimum_order_shortfall_units(quantity_units: int, minimum_order_units: int) -> int:
    """Units still needed to reach a supplier minimum order quantity.

    Meeting or beating the minimum leaves a shortfall of exactly zero;
    the caller decides whether to top up or abandon the order.
    """
    validation.require_non_negative("quantity_units", quantity_units)
    validation.require_non_negative("minimum_order_units", minimum_order_units)
    if quantity_units >= minimum_order_units:
        return 0
    return minimum_order_units - quantity_units
