"""Panel material recovery economics: recovered value against process cost.

Mass is integer grams, money is integer cents, prices and fees are cents per
kilogram and ratios are integer basis points (bp, where ``FULL_BP`` is 100%).
All arithmetic is exact integer arithmetic; where a division cannot be exact
the rounding direction is stated in the function docstring. Recovered value
floors, so a fraction of a cent of material is never claimed as revenue,
while processing, transport and disposal costs round up, so a fraction of a
cent owed is never dropped. A ratio whose denominator is absent returns
``None`` -- unknown -- rather than a fabricated zero, and a positive amount
spread over no panels at all is a contradiction and is refused. Net value
stays signed: recovery that costs more than the material is worth is a real
outcome, not an error to clamp away.
"""

from __future__ import annotations

from solarline import validation
from solarline.errors import InputError

__all__ = [
    "avoided_landfill_cost_cents",
    "break_even_price_cents_per_kg",
    "mass_per_panel_grams",
    "material_value_cents",
    "net_recovery_value_cents",
    "processing_cost_cents",
    "processing_margin_bp",
    "purity_adjusted_value_cents",
    "recovered_material_grams",
    "recovery_rate_bp",
    "residue_disposal_cost_cents",
    "residue_grams",
    "silver_yield_grams",
    "transport_cost_cents",
    "value_per_panel_cents",
]


def _per_panel(amount: int, panel_count: int, amount_field: str) -> int | None:
    """An amount spread over panels, floored; unknown for an empty batch."""
    validation.require_non_negative(amount_field, amount)
    validation.require_non_negative("panel_count", panel_count)
    if panel_count == 0:
        if amount > 0:
            raise InputError("bad_value", f"{amount_field} with no panels to spread over")
        return None
    return amount // panel_count


def recovered_material_grams(input_grams: int, recovery_bp: int) -> int:
    """Material actually recovered from the input mass, floored to grams."""
    validation.require_non_negative("input_grams", input_grams)
    validation.require_bp("recovery_bp", recovery_bp)
    return input_grams * recovery_bp // validation.FULL_BP


def residue_grams(input_grams: int, recovered_grams: int) -> int:
    """Mass left over after recovery; recovering more than input is refused."""
    validation.require_non_negative("input_grams", input_grams)
    validation.require_non_negative("recovered_grams", recovered_grams)
    if recovered_grams > input_grams:
        raise InputError("bad_value", "recovered_grams must not exceed input_grams")
    return input_grams - recovered_grams


def material_value_cents(recovered_grams: int, price_cents_per_kg: int) -> int:
    """Sale value of recovered material, floored to whole cents."""
    validation.require_non_negative("recovered_grams", recovered_grams)
    validation.require_non_negative("price_cents_per_kg", price_cents_per_kg)
    return recovered_grams * price_cents_per_kg // 1_000


def processing_cost_cents(input_grams: int, cost_cents_per_kg: int) -> int:
    """Cost of processing the input mass, rounded up to whole cents."""
    validation.require_non_negative("input_grams", input_grams)
    validation.require_non_negative("cost_cents_per_kg", cost_cents_per_kg)
    return validation.ceil_div(input_grams * cost_cents_per_kg, 1_000)


def net_recovery_value_cents(material_value: int, processing_cost: int, transport_cost: int) -> int:
    """Recovered value after processing and transport; may be negative."""
    validation.require_non_negative("material_value_cents", material_value)
    validation.require_non_negative("processing_cost_cents", processing_cost)
    validation.require_non_negative("transport_cost_cents", transport_cost)
    return material_value - processing_cost - transport_cost


def recovery_rate_bp(recovered_grams: int, input_grams: int) -> int | None:
    """Recovered share of input mass, in bp; unknown for no input."""
    return validation.ratio_bp("recovered_grams", recovered_grams, "input_grams", input_grams)


def value_per_panel_cents(total_value_cents: int, panel_count: int) -> int | None:
    """Recovered value attributable to each panel, floored to cents."""
    return _per_panel(total_value_cents, panel_count, "total_value_cents")


def mass_per_panel_grams(total_grams: int, panel_count: int) -> int | None:
    """Input mass attributable to each panel, floored to grams."""
    return _per_panel(total_grams, panel_count, "total_grams")


def break_even_price_cents_per_kg(total_cost_cents: int, recovered_grams: int) -> int | None:
    """Material price at which recovery exactly covers its costs.

    Rounds up, so selling at the stated price truly covers the cost, and is
    unknown when nothing was recovered to sell.
    """
    validation.require_non_negative("total_cost_cents", total_cost_cents)
    validation.require_non_negative("recovered_grams", recovered_grams)
    if recovered_grams == 0:
        return None
    return validation.ceil_div(total_cost_cents * 1_000, recovered_grams)


def avoided_landfill_cost_cents(diverted_grams: int, landfill_fee_cents_per_kg: int) -> int:
    """Landfill fee avoided by diverting mass to recovery, floored."""
    validation.require_non_negative("diverted_grams", diverted_grams)
    validation.require_non_negative("landfill_fee_cents_per_kg", landfill_fee_cents_per_kg)
    return diverted_grams * landfill_fee_cents_per_kg // 1_000


def purity_adjusted_value_cents(gross_value_cents: int, purity_bp: int) -> int:
    """Value after discounting for impurity, floored to whole cents."""
    validation.require_non_negative("gross_value_cents", gross_value_cents)
    validation.require_bp("purity_bp", purity_bp)
    return gross_value_cents * purity_bp // validation.FULL_BP


def silver_yield_grams(panel_count: int, silver_grams_per_panel: int, recovery_bp: int) -> int:
    """Silver recovered from a batch of panels, floored to whole grams."""
    validation.require_non_negative("panel_count", panel_count)
    validation.require_non_negative("silver_grams_per_panel", silver_grams_per_panel)
    validation.require_bp("recovery_bp", recovery_bp)
    return panel_count * silver_grams_per_panel * recovery_bp // validation.FULL_BP


def transport_cost_cents(mass_grams: int, distance_km: int, rate_cents_per_kg_km: int) -> int:
    """Haulage cost by mass and distance, rounded up to whole cents."""
    validation.require_non_negative("mass_grams", mass_grams)
    validation.require_non_negative("distance_km", distance_km)
    validation.require_non_negative("rate_cents_per_kg_km", rate_cents_per_kg_km)
    return validation.ceil_div(mass_grams * distance_km * rate_cents_per_kg_km, 1_000)


def processing_margin_bp(gross_value_cents: int, total_cost_cents: int) -> int | None:
    """Net margin as a signed share of gross value, in bp.

    Negative when costs exceed value; unknown when there is no value to
    measure against, and truncated toward zero either way.
    """
    validation.require_non_negative("gross_value_cents", gross_value_cents)
    validation.require_non_negative("total_cost_cents", total_cost_cents)
    if gross_value_cents == 0:
        return None
    difference = gross_value_cents - total_cost_cents
    if difference >= 0:
        return difference * validation.FULL_BP // gross_value_cents
    return -((-difference) * validation.FULL_BP // gross_value_cents)


def residue_disposal_cost_cents(residue_mass_grams: int, fee_cents_per_kg: int) -> int:
    """Cost of disposing of unrecovered residue, rounded up to cents."""
    validation.require_non_negative("residue_mass_grams", residue_mass_grams)
    validation.require_non_negative("fee_cents_per_kg", fee_cents_per_kg)
    return validation.ceil_div(residue_mass_grams * fee_cents_per_kg, 1_000)
