"""Floating photovoltaic arithmetic: buoyancy, mooring and yield.

Mass is integer grams, area integer square metres, power integer
watts, energy integer watt-hours, money integer cents and ratios
integer basis points.  Water displacement uses the stated density
premise of one kilogram per litre; every division that cannot be
exact states its rounding direction, and unknown denominators
return ``None`` rather than a fabricated zero.
"""

from __future__ import annotations

from solarline import validation

__all__ = [
    "array_mass_grams",
    "buoyancy_margin_grams",
    "displaced_litres",
    "draft_mm",
    "evaporation_saved_litres",
    "float_count_needed",
    "freeboard_mm",
    "mooring_load_newtons",
    "panel_density_w_per_m2",
    "reservoir_coverage_bp",
    "tilt_yield_factor_bp",
    "water_cooling_gain_bp",
    "wave_clearance_mm",
    "wind_fetch_exposure_bp",
]


def array_mass_grams(panel_count: int, panel_mass_grams: int, float_mass_grams: int) -> int:
    """Total floating mass of panels plus their floats, in grams."""
    validation.require_non_negative("panel_count", panel_count)
    validation.require_non_negative("panel_mass_grams", panel_mass_grams)
    validation.require_non_negative("float_mass_grams", float_mass_grams)
    return panel_count * (panel_mass_grams + float_mass_grams)


def displaced_litres(mass_grams: int) -> int:
    """Litres displaced at one kilogram per litre, rounding up."""
    validation.require_non_negative("mass_grams", mass_grams)
    return validation.ceil_div(mass_grams, 1000)


def buoyancy_margin_grams(displacement_capacity_grams: int, load_grams: int) -> int:
    """Reserve buoyancy in grams; negative when overloaded, kept signed."""
    validation.require_non_negative("displacement_capacity_grams", displacement_capacity_grams)
    validation.require_non_negative("load_grams", load_grams)
    return displacement_capacity_grams - load_grams


def draft_mm(mass_grams: int, waterplane_area_m2: int) -> int | None:
    """Draft in millimetres over the waterplane; unknown with no area."""
    validation.require_non_negative("mass_grams", mass_grams)
    validation.require_non_negative("waterplane_area_m2", waterplane_area_m2)
    if waterplane_area_m2 == 0:
        return None
    # One millimetre over one square metre is one litre, one kilogram.
    return validation.ceil_div(mass_grams, waterplane_area_m2 * 1000)


def freeboard_mm(float_height_mm: int, draft_mm_value: int) -> int:
    """Freeboard above water in millimetres; signed when awash."""
    validation.require_non_negative("float_height_mm", float_height_mm)
    validation.require_non_negative("draft_mm_value", draft_mm_value)
    return float_height_mm - draft_mm_value


def float_count_needed(total_mass_grams: int, capacity_per_float_grams: int) -> int:
    """Floats required to carry the mass, rounding up."""
    validation.require_non_negative("total_mass_grams", total_mass_grams)
    validation.require_positive("capacity_per_float_grams", capacity_per_float_grams)
    return validation.ceil_div(total_mass_grams, capacity_per_float_grams)


def reservoir_coverage_bp(array_area_m2: int, reservoir_area_m2: int) -> int | None:
    """Share of the reservoir covered; unknown with no reservoir area."""
    return validation.ratio_bp(
        "array_area_m2", array_area_m2, "reservoir_area_m2", reservoir_area_m2
    )


def evaporation_saved_litres(covered_m2: int, evaporation_mm_per_day: int, days: int) -> int:
    """Evaporation avoided under the array, in litres."""
    validation.require_non_negative("covered_m2", covered_m2)
    validation.require_non_negative("evaporation_mm_per_day", evaporation_mm_per_day)
    validation.require_non_negative("days", days)
    return covered_m2 * evaporation_mm_per_day * days


def panel_density_w_per_m2(capacity_w: int, area_m2: int) -> int | None:
    """Installed watts per square metre; unknown with no area."""
    validation.require_non_negative("capacity_w", capacity_w)
    validation.require_non_negative("area_m2", area_m2)
    if area_m2 == 0:
        return None
    return capacity_w // area_m2


def water_cooling_gain_bp(temperature_drop_deci_c: int, gain_bp_per_degree: int) -> int:
    """Yield gain from water cooling, in bp of the land-based yield."""
    validation.require_non_negative("temperature_drop_deci_c", temperature_drop_deci_c)
    validation.require_non_negative("gain_bp_per_degree", gain_bp_per_degree)
    return temperature_drop_deci_c * gain_bp_per_degree // 10


def tilt_yield_factor_bp(tilt_deg: int, optimal_tilt_deg: int) -> int:
    """Yield retained at a float tilt versus optimal, in bp.

    The premise is a two bp loss per degree of deviation, floored
    at zero retained yield rather than going negative.
    """
    validation.require_range("tilt_deg", tilt_deg, 0, 90)
    validation.require_range("optimal_tilt_deg", optimal_tilt_deg, 0, 90)
    loss = abs(tilt_deg - optimal_tilt_deg) * 2
    return max(validation.FULL_BP - loss, 0)


def mooring_load_newtons(wind_pressure_pa: int, exposed_area_m2: int) -> int:
    """Steady wind load on moorings in newtons (pascals times area)."""
    validation.require_non_negative("wind_pressure_pa", wind_pressure_pa)
    validation.require_non_negative("exposed_area_m2", exposed_area_m2)
    return wind_pressure_pa * exposed_area_m2


def wave_clearance_mm(freeboard_mm_value: int, wave_height_mm: int) -> int:
    """Clearance left under the stated wave; signed when overtopped."""
    validation.require_non_negative("freeboard_mm_value", freeboard_mm_value)
    validation.require_non_negative("wave_height_mm", wave_height_mm)
    return freeboard_mm_value - wave_height_mm


def wind_fetch_exposure_bp(fetch_m: int, sheltered_fetch_m: int) -> int | None:
    """Open-water fetch as a share of sheltered fetch, uncapped."""
    validation.require_non_negative("fetch_m", fetch_m)
    validation.require_non_negative("sheltered_fetch_m", sheltered_fetch_m)
    if sheltered_fetch_m == 0:
        return None
    return fetch_m * validation.FULL_BP // sheltered_fetch_m
