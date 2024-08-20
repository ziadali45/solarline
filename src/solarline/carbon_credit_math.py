"""Carbon-credit accounting: issuance, buffer withholding, sale.

This is credit accounting, not emissions physics: avoided mass is
integer kilograms, one credit is one whole tonne (1_000 kg), money
is integer cents and withholding or adjustment shares are basis
points (bp, 10_000 bp is 100%).  Only whole credits are issued; the
sub-tonne remainder stays unissued rather than being rounded into a
credit nobody verified.  Division truncates toward zero, signed net
revenue included.  A per-credit figure with no credits issued
returns ``None``.  Releasing more buffer than was withheld is a
contradiction and is refused.
"""

from __future__ import annotations

from solarline import validation
from solarline.errors import InputError

__all__ = [
    "avoided_kg",
    "buffer_release_credits",
    "buffer_withheld_credits",
    "credit_balance_credits",
    "credit_revenue_cents",
    "creditable_kg",
    "credits_to_offset_kg",
    "effective_price_per_gross_credit_cents",
    "gross_credits",
    "issuance_rate_bp",
    "net_credit_revenue_cents",
    "net_issuable_credits",
    "remaining_buffer_credits",
    "verification_cost_per_credit_cents",
]


def avoided_kg(generated_wh: int, grid_factor_g_per_kwh: int) -> int:
    """Avoided emissions in whole kilograms from generated energy."""
    validation.require_non_negative("generated_wh", generated_wh)
    validation.require_non_negative("grid_factor_g_per_kwh", grid_factor_g_per_kwh)
    return generated_wh * grid_factor_g_per_kwh // 1_000_000


def creditable_kg(mass_kg: int, additionality_bp: int, leakage_bp: int) -> int:
    """Mass surviving both adjustments, in the registry's order."""
    validation.require_non_negative("mass_kg", mass_kg)
    validation.require_bp("additionality_bp", additionality_bp)
    validation.require_bp("leakage_bp", leakage_bp)
    adjusted = mass_kg * additionality_bp // validation.FULL_BP
    return adjusted - adjusted * leakage_bp // validation.FULL_BP


def gross_credits(mass_kg: int) -> int:
    """Whole credits a creditable mass supports; remainder unissued."""
    validation.require_non_negative("mass_kg", mass_kg)
    return mass_kg // 1_000


def buffer_withheld_credits(gross_count: int, buffer_bp: int) -> int:
    """Credits held in the buffer pool against future reversal."""
    validation.require_non_negative("gross_count", gross_count)
    validation.require_bp("buffer_bp", buffer_bp)
    return gross_count * buffer_bp // validation.FULL_BP


def net_issuable_credits(gross_count: int, buffer_bp: int) -> int:
    """Credits actually issued to the project after buffer withholding."""
    validation.require_non_negative("gross_count", gross_count)
    validation.require_bp("buffer_bp", buffer_bp)
    withheld = gross_count * buffer_bp // validation.FULL_BP
    return gross_count - withheld


def issuance_rate_bp(net_credits: int, gross_count: int) -> int | None:
    """Share of gross credits that reached the project account."""
    return validation.ratio_bp("net_credits", net_credits, "gross_count", gross_count)


def buffer_release_credits(withheld_credits: int, release_bp: int) -> int:
    """Buffer credits released back once the risk period passes."""
    validation.require_non_negative("withheld_credits", withheld_credits)
    validation.require_bp("release_bp", release_bp)
    return withheld_credits * release_bp // validation.FULL_BP


def remaining_buffer_credits(withheld_credits: int, released_credits: int) -> int:
    """Buffer still held; releasing more than was withheld is refused."""
    validation.require_non_negative("withheld_credits", withheld_credits)
    validation.require_non_negative("released_credits", released_credits)
    if released_credits > withheld_credits:
        raise InputError("bad_value", "released_credits must not exceed withheld_credits")
    return withheld_credits - released_credits


def credit_revenue_cents(net_credits: int, price_cents: int) -> int:
    """Sale proceeds for issued credits at the agreed price."""
    validation.require_non_negative("net_credits", net_credits)
    validation.require_non_negative("price_cents", price_cents)
    return net_credits * price_cents


def verification_cost_per_credit_cents(cost_cents: int, net_credits: int) -> int | None:
    """Verification spend spread over issued credits; unknown if none."""
    validation.require_non_negative("cost_cents", cost_cents)
    validation.require_non_negative("net_credits", net_credits)
    if net_credits == 0:
        return None
    return cost_cents // net_credits


def net_credit_revenue_cents(
    revenue_cents: int, verification_cents: int, registry_cents: int
) -> int:
    """Signed credit income after verification and registry charges."""
    validation.require_non_negative("revenue_cents", revenue_cents)
    validation.require_non_negative("verification_cents", verification_cents)
    validation.require_non_negative("registry_cents", registry_cents)
    return revenue_cents - verification_cents - registry_cents


def credits_to_offset_kg(emissions_kg: int) -> int:
    """Whole credits needed to offset a mass, rounded up, never short."""
    validation.require_non_negative("emissions_kg", emissions_kg)
    return validation.ceil_div(emissions_kg, 1_000)


def credit_balance_credits(held_credits: int, required_credits: int) -> int:
    """Signed credit position; negative is the shortfall still to buy."""
    validation.require_non_negative("held_credits", held_credits)
    validation.require_non_negative("required_credits", required_credits)
    return held_credits - required_credits


def effective_price_per_gross_credit_cents(net_cents: int, gross_count: int) -> int | None:
    """Signed net revenue per gross credit, buffer drag included."""
    validation.require_range("net_cents", net_cents, -(10**12), 10**12)
    validation.require_non_negative("gross_count", gross_count)
    if gross_count == 0:
        return None
    if net_cents >= 0:
        return net_cents // gross_count
    return -((-net_cents) // gross_count)
