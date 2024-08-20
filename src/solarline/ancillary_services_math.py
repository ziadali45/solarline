"""Ancillary-services arithmetic: reserve, frequency response, activation.

Power is integer watts, energy integer watt-hours (Wh), money integer
cents and shares or availability basis points (bp, 10_000 bp is
100%).  Holding prices are cents per kilowatt-hour held; activation
prices are cents per kilowatt-hour actually delivered.  Division
truncates toward zero, signed net revenue included.  A per-kilowatt
figure with nothing reserved returns ``None``.  Reserve larger than
the unit, or delivery beyond the instruction, contradicts the record
and is refused rather than trimmed to fit.
"""

from __future__ import annotations

from solarline import validation
from solarline.errors import InputError

__all__ = [
    "activation_energy_wh",
    "activation_payment_cents",
    "ancillary_availability_bp",
    "frequency_response_payment_cents",
    "headroom_after_reserve_w",
    "net_ancillary_revenue_cents",
    "non_delivery_charge_cents",
    "required_reserve_w",
    "reserve_capacity_w",
    "reserve_holding_cost_cents",
    "reserve_utilisation_bp",
    "response_accuracy_bp",
    "revenue_per_reserved_kw_cents",
    "shortfall_energy_wh",
]


def reserve_capacity_w(rated_w: int, share_bp: int) -> int:
    """Slice of rated power held back for ancillary duty."""
    validation.require_non_negative("rated_w", rated_w)
    validation.require_bp("share_bp", share_bp)
    return rated_w * share_bp // validation.FULL_BP


def headroom_after_reserve_w(rated_w: int, reserved_w: int) -> int:
    """Power still free for energy sales once reserve is set aside."""
    validation.require_non_negative("rated_w", rated_w)
    validation.require_non_negative("reserved_w", reserved_w)
    if reserved_w > rated_w:
        raise InputError("bad_value", "reserved_w must not exceed rated_w")
    return rated_w - reserved_w


def required_reserve_w(peak_demand_w: int, reserve_margin_bp: int) -> int:
    """Reserve a system operator demands against peak, rounded up."""
    validation.require_non_negative("peak_demand_w", peak_demand_w)
    validation.require_bp("reserve_margin_bp", reserve_margin_bp)
    return validation.ceil_div(peak_demand_w * reserve_margin_bp, validation.FULL_BP)


def frequency_response_payment_cents(
    reserved_w: int,
    rate_cents: int,
    hours: int,
    availability_bp: int,
) -> int:
    """Holding payment for frequency response, scaled by availability."""
    validation.require_non_negative("reserved_w", reserved_w)
    validation.require_non_negative("rate_cents", rate_cents)
    validation.require_non_negative("hours", hours)
    validation.require_bp("availability_bp", availability_bp)
    held = reserved_w * rate_cents * hours
    return held * availability_bp // (1_000 * validation.FULL_BP)


def activation_energy_wh(activated_w: int, minutes: int) -> int:
    """Energy delivered while an activation instruction ran."""
    validation.require_non_negative("activated_w", activated_w)
    validation.require_non_negative("minutes", minutes)
    return activated_w * minutes // 60


def activation_payment_cents(activation_wh: int, price_cents: int) -> int:
    """Payment for activated energy at the activation price."""
    validation.require_non_negative("activation_wh", activation_wh)
    validation.require_non_negative("price_cents", price_cents)
    whole_kwh, part_wh = divmod(activation_wh, 1_000)
    return whole_kwh * price_cents + part_wh * price_cents // 1_000


def ancillary_availability_bp(available_minutes: int, window_minutes: int) -> int | None:
    """Share of the contracted window the unit stood ready."""
    return validation.ratio_bp(
        "available_minutes", available_minutes, "window_minutes", window_minutes
    )


def response_accuracy_bp(delivered_w: int, instructed_w: int) -> int | None:
    """Delivered response as a share of what was instructed."""
    return validation.ratio_bp("delivered_w", delivered_w, "instructed_w", instructed_w)


def reserve_utilisation_bp(activated_wh: int, reserved_wh: int) -> int | None:
    """Share of reserved energy headroom that activations actually used."""
    return validation.ratio_bp("activated_wh", activated_wh, "reserved_wh", reserved_wh)


def shortfall_energy_wh(instructed_wh: int, delivered_wh: int) -> int:
    """Instructed energy that never arrived; over-delivery is refused."""
    validation.require_non_negative("instructed_wh", instructed_wh)
    validation.require_non_negative("delivered_wh", delivered_wh)
    if delivered_wh > instructed_wh:
        raise InputError("bad_value", "delivered_wh must not exceed instructed_wh")
    return instructed_wh - delivered_wh


def non_delivery_charge_cents(shortfall_wh: int, charge_cents: int, multiplier_bp: int) -> int:
    """Charge for undelivered energy, at a contractual multiplier."""
    validation.require_non_negative("shortfall_wh", shortfall_wh)
    validation.require_non_negative("charge_cents", charge_cents)
    validation.require_bp("multiplier_bp", multiplier_bp, maximum=30_000)
    return shortfall_wh * charge_cents * multiplier_bp // (1_000 * validation.FULL_BP)


def reserve_holding_cost_cents(reserved_w: int, hours: int, forgone_cents: int) -> int:
    """Energy-market income given up while capacity sat in reserve."""
    validation.require_non_negative("reserved_w", reserved_w)
    validation.require_non_negative("hours", hours)
    validation.require_non_negative("forgone_cents", forgone_cents)
    return reserved_w * hours * forgone_cents // 1_000


def net_ancillary_revenue_cents(
    gross_cents: int, charges_cents: int, holding_cost_cents: int
) -> int:
    """Signed ancillary income after charges and forgone energy sales."""
    validation.require_non_negative("gross_cents", gross_cents)
    validation.require_non_negative("charges_cents", charges_cents)
    validation.require_non_negative("holding_cost_cents", holding_cost_cents)
    return gross_cents - charges_cents - holding_cost_cents


def revenue_per_reserved_kw_cents(revenue_cents: int, reserved_w: int) -> int | None:
    """Ancillary revenue per reserved kilowatt; unknown if none held."""
    validation.require_non_negative("revenue_cents", revenue_cents)
    validation.require_non_negative("reserved_w", reserved_w)
    if reserved_w == 0:
        return None
    return revenue_cents * 1_000 // reserved_w
