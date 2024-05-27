"""Solar carport canopy, structure and EV-charging arithmetic.

Counts are whole parking bays, posts and vehicles; area is square
decimetres (dm2), bay dimensions are millimetres, steel is whole
kilograms, concrete is litres, energy is watt-hours, power is watts
and money is integer cents, with rates in basis points (bp).
Material orders round up so a pour or a steel delivery never falls
short; revenue truncates.  Per-bay figures with no bays, and a
return with no capital, come back ``None``.
"""

from __future__ import annotations

from solarline.errors import InputError
from solarline.validation import (
    FULL_BP,
    ceil_div,
    ratio_bp,
    require_bp,
    require_non_negative,
    require_positive,
    require_range,
)

__all__ = [
    "annual_generation_wh",
    "canopy_area_dm2",
    "canopy_capacity_w",
    "charging_revenue_cents",
    "ev_charging_energy_wh",
    "ev_sessions_supported",
    "export_energy_wh",
    "foundation_concrete_litres",
    "parking_coverage_bp",
    "revenue_per_bay_cents",
    "simple_return_bp",
    "steel_per_bay_kg",
    "total_steel_kg",
]


def canopy_capacity_w(bays: int, watts_per_bay: int) -> int:
    """Nameplate watts of a canopy built bay by identical bay."""
    require_non_negative("bays", bays)
    require_non_negative("watts_per_bay", watts_per_bay)
    return bays * watts_per_bay


def parking_coverage_bp(covered_bays: int, total_bays: int) -> int | None:
    """Share of the car park under canopy; unknown for an empty lot."""
    return ratio_bp("covered_bays", covered_bays, "total_bays", total_bays)


def canopy_area_dm2(bays: int, bay_width_mm: int, bay_length_mm: int) -> int:
    """Roof plan area from bay dimensions, millimetres to dm2."""
    require_non_negative("bays", bays)
    require_positive("bay_width_mm", bay_width_mm)
    require_positive("bay_length_mm", bay_length_mm)
    return bays * bay_width_mm * bay_length_mm // 10_000


def steel_per_bay_kg(total_steel_kg: int, bays: int) -> int | None:
    """Structural steel intensity per bay; unknown with no bays."""
    require_non_negative("total_steel_kg", total_steel_kg)
    require_non_negative("bays", bays)
    if bays == 0:
        return None
    return total_steel_kg // bays


def total_steel_kg(bays: int, kg_per_bay: int, contingency_bp: int) -> int:
    """Steel order including a contingency margin, rounded up."""
    require_non_negative("bays", bays)
    require_non_negative("kg_per_bay", kg_per_bay)
    require_bp("contingency_bp", contingency_bp)
    return ceil_div(bays * kg_per_bay * (FULL_BP + contingency_bp), FULL_BP)


def ev_charging_energy_wh(vehicles: int, wh_per_vehicle: int, utilisation_bp: int) -> int:
    """Daily charging demand at the chargers' expected utilisation."""
    require_non_negative("vehicles", vehicles)
    require_non_negative("wh_per_vehicle", wh_per_vehicle)
    require_bp("utilisation_bp", utilisation_bp)
    return vehicles * wh_per_vehicle * utilisation_bp // FULL_BP


def ev_sessions_supported(available_wh: int, wh_per_session: int) -> int:
    """Whole charging sessions the day's generation can carry."""
    require_non_negative("available_wh", available_wh)
    require_positive("wh_per_session", wh_per_session)
    return available_wh // wh_per_session


def charging_revenue_cents(energy_wh: int, price_cents_per_kwh: int) -> int:
    """Charging takings, truncated to whole cents actually earned."""
    require_non_negative("energy_wh", energy_wh)
    require_non_negative("price_cents_per_kwh", price_cents_per_kwh)
    return energy_wh * price_cents_per_kwh // 1_000


def annual_generation_wh(capacity_w: int, sun_hours_year: int, derate_bp: int) -> int:
    """Yearly canopy harvest after soiling and inverter derating."""
    require_non_negative("capacity_w", capacity_w)
    require_range("sun_hours_year", sun_hours_year, 0, 8_760)
    require_bp("derate_bp", derate_bp)
    return capacity_w * sun_hours_year * derate_bp // FULL_BP


def export_energy_wh(generated_wh: int, self_consumed_wh: int) -> int:
    """Surplus sent to the grid once site demand is served."""
    require_non_negative("generated_wh", generated_wh)
    require_non_negative("self_consumed_wh", self_consumed_wh)
    if self_consumed_wh > generated_wh:
        raise InputError("bad_value", "self_consumed_wh must not exceed generated_wh")
    return generated_wh - self_consumed_wh


def revenue_per_bay_cents(annual_revenue_cents: int, bays: int) -> int | None:
    """Annual takings spread over bays; unknown for a bay-free site."""
    require_non_negative("annual_revenue_cents", annual_revenue_cents)
    require_non_negative("bays", bays)
    if bays == 0:
        return None
    return annual_revenue_cents // bays


def foundation_concrete_litres(posts: int, litres_per_post: int, waste_bp: int) -> int:
    """Concrete to order: each footing plus its waste allowance."""
    require_non_negative("posts", posts)
    require_non_negative("litres_per_post", litres_per_post)
    require_bp("waste_bp", waste_bp)
    waste_per_post = ceil_div(litres_per_post * waste_bp, FULL_BP)
    return posts * (litres_per_post + waste_per_post)


def simple_return_bp(annual_revenue_cents: int, capital_cents: int) -> int | None:
    """Gross yearly return on capital; unknown if nothing was spent."""
    require_non_negative("annual_revenue_cents", annual_revenue_cents)
    require_non_negative("capital_cents", capital_cents)
    if capital_cents == 0:
        return None
    return annual_revenue_cents * FULL_BP // capital_cents
