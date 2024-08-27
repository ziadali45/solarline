"""Snow load, shedding and clearing arithmetic in exact integer units.

Depths, fence heights and frame lips are whole millimetres, areas are
square metres, density is kilograms per cubic metre and load is
kilograms per square metre.  Shares are basis points (bp, 10_000 bp is
100%), money is cents, energy is watt-hours and durations are days, so
every result is reproducible by hand.  A ratio whose denominator is
absent returns ``None`` -- unknown -- rather than a fabricated zero.
Margins and net benefits stay signed: a negative structural margin or
clearing benefit is a real answer, never floored at zero.
"""

from __future__ import annotations

# Typed refusals and shared exact-integer guards, as elsewhere.
from solarline import errors, validation

__all__ = [
    "freeze_thaw_damage_index",
    "panel_snow_coverage_bp",
    "snow_albedo_gain_bp",
    "snow_clearing_net_benefit_cents",
    "snow_drift_depth_mm",
    "snow_fence_reduction_bp",
    "snow_load_on_tilt_kg_per_m2",
    "snow_melt_water_litres",
    "snow_removal_crew_size",
    "snow_shedding_days",
    "snow_structural_margin_bp",
    "snow_yield_loss_bp",
]

_MAX_DEPTH_MM = 3_000
_MIN_DENSITY_KG_M3 = 50
_MAX_DENSITY_KG_M3 = 600
_FULL_COVER_DEPTH_MM = 40
_REFERENCE_CLEARING_DEPTH_MM = 100


def _require_tilt(tilt_degrees: int) -> int:
    """Refuse a tilt outside flat-to-vertical, the model's whole span."""
    return validation.require_range("tilt_degrees", tilt_degrees, 0, 90)


def _require_density(density_kg_per_m3: int) -> int:
    """Refuse densities from fresh powder below to saturated slush above."""
    return validation.require_range(
        "density_kg_per_m3", density_kg_per_m3, _MIN_DENSITY_KG_M3, _MAX_DENSITY_KG_M3
    )


def snow_load_on_tilt_kg_per_m2(
    snow_depth_mm: int, density_kg_per_m3: int, tilt_degrees: int
) -> int:
    """Weight pressing on a tilted plane, easing as snow slides off.

    Flat load is depth times density; the retained share falls
    linearly with tilt, reaching nothing on a vertical facade.
    """
    validation.require_range("snow_depth_mm", snow_depth_mm, 0, _MAX_DEPTH_MM)
    _require_density(density_kg_per_m3)
    _require_tilt(tilt_degrees)
    flat_load = snow_depth_mm * density_kg_per_m3 // 1_000
    return flat_load * (90 - tilt_degrees) // 90


def snow_shedding_days(snow_depth_mm: int, tilt_degrees: int, melt_mm_per_day: int) -> int:
    """Days until the pack clears, tilt doubling the melt-only rate.

    A vertical array sheds twice as fast as a flat one at the same
    melt rate; a bare array needs no days however slow the melt.
    """
    validation.require_range("snow_depth_mm", snow_depth_mm, 0, _MAX_DEPTH_MM)
    _require_tilt(tilt_degrees)
    validation.require_non_negative("melt_mm_per_day", melt_mm_per_day)
    if snow_depth_mm == 0:
        return 0
    if melt_mm_per_day == 0:
        raise errors.InputError("bad_value", "melt_mm_per_day must be positive while snow remains")
    return validation.ceil_div(snow_depth_mm * 90, melt_mm_per_day * (90 + tilt_degrees))


def snow_yield_loss_bp(
    covered_area_m2: int, total_area_m2: int, snow_opacity_bp: int
) -> int | None:
    """Yield share lost to the covered fraction, dimmed by opacity.

    Thin translucent snow lets some light through, so the covered
    share is scaled by opacity; no array at all is unknown, not zero.
    """
    validation.require_bp("snow_opacity_bp", snow_opacity_bp)
    covered_bp = validation.ratio_bp(
        "covered_area_m2", covered_area_m2, "total_area_m2", total_area_m2
    )
    if covered_bp is None:
        return None
    return covered_bp * snow_opacity_bp // validation.FULL_BP


def snow_clearing_net_benefit_cents(
    recovered_energy_wh: int, price_cents_per_kwh: int, clearing_cost_cents: int
) -> int:
    """Signed value of clearing: recovered energy less the crew bill.

    Negative means the snow would have melted cheaper than the crew
    that removed it, which is exactly the decision this informs.
    """
    validation.require_non_negative("recovered_energy_wh", recovered_energy_wh)
    validation.require_non_negative("price_cents_per_kwh", price_cents_per_kwh)
    validation.require_non_negative("clearing_cost_cents", clearing_cost_cents)
    return recovered_energy_wh * price_cents_per_kwh // 1_000 - clearing_cost_cents


def snow_melt_water_litres(snow_depth_mm: int, area_m2: int, density_kg_per_m3: int) -> int:
    """Meltwater volume from a snowpack, for drainage and soiling wash.

    Snow mass in kilograms is the same number as meltwater litres,
    since a litre of water weighs a kilogram.
    """
    validation.require_range("snow_depth_mm", snow_depth_mm, 0, _MAX_DEPTH_MM)
    validation.require_non_negative("area_m2", area_m2)
    _require_density(density_kg_per_m3)
    return snow_depth_mm * area_m2 * density_kg_per_m3 // 1_000


def snow_drift_depth_mm(base_depth_mm: int, wind_fetch_m: int, obstruction_height_mm: int) -> int:
    """Depth where wind piles snow against a row or parapet.

    The drift grows with open fetch but saturates toward the
    obstruction height, which is the most snow it can trap.
    """
    validation.require_range("base_depth_mm", base_depth_mm, 0, _MAX_DEPTH_MM)
    validation.require_range("wind_fetch_m", wind_fetch_m, 0, 500)
    validation.require_non_negative("obstruction_height_mm", obstruction_height_mm)
    return base_depth_mm + obstruction_height_mm * wind_fetch_m // (wind_fetch_m + 20)


def panel_snow_coverage_bp(snow_depth_mm: int, tilt_degrees: int, frame_lip_mm: int) -> int:
    """Share of the glass blanketed, given tilt and the frame lip.

    Retained depth rises toward full cover asymptotically: the lip
    holds a deeper pack before the last clear strip disappears.
    """
    validation.require_range("snow_depth_mm", snow_depth_mm, 0, _MAX_DEPTH_MM)
    _require_tilt(tilt_degrees)
    validation.require_range("frame_lip_mm", frame_lip_mm, 0, 100)
    retained_mm = snow_depth_mm * (90 - tilt_degrees) // 90
    return retained_mm * validation.FULL_BP // (retained_mm + _FULL_COVER_DEPTH_MM + frame_lip_mm)


def snow_structural_margin_bp(design_load_kg_per_m2: int, actual_load_kg_per_m2: int) -> int | None:
    """Signed headroom against the design snow load, in bp of design.

    Negative means the structure carries more than it was rated for;
    with no design load and no snow the margin is unknown.
    """
    validation.require_non_negative("design_load_kg_per_m2", design_load_kg_per_m2)
    validation.require_non_negative("actual_load_kg_per_m2", actual_load_kg_per_m2)
    if design_load_kg_per_m2 == 0:
        if actual_load_kg_per_m2 > 0:
            raise errors.InputError(
                "bad_value", "actual_load_kg_per_m2 given without a design load"
            )
        return None
    return (
        (design_load_kg_per_m2 - actual_load_kg_per_m2)
        * validation.FULL_BP
        // design_load_kg_per_m2
    )


def snow_fence_reduction_bp(fence_height_mm: int, distance_m: int, porosity_bp: int) -> int:
    """Drift reduction downwind of a snow fence, fading with distance.

    A half-open fence slows wind without a turbulent scour zone, so
    porosity costs only half its share of the shelter effect.
    """
    validation.require_range("fence_height_mm", fence_height_mm, 0, 3_000)
    validation.require_non_negative("distance_m", distance_m)
    validation.require_bp("porosity_bp", porosity_bp)
    if fence_height_mm == 0:
        return 0
    shelter_bp = validation.FULL_BP - porosity_bp // 2
    return shelter_bp * fence_height_mm // (fence_height_mm + distance_m * 500)


def snow_albedo_gain_bp(ground_albedo_bp: int, bifaciality_bp: int, ground_coverage_bp: int) -> int:
    """Rear-side gain from light bounced off a snow-covered field.

    Only about a quarter of the reflected light reaches the rear
    glass, hence the fourfold divisor on the three-way product.
    """
    validation.require_bp("ground_albedo_bp", ground_albedo_bp)
    validation.require_bp("bifaciality_bp", bifaciality_bp)
    validation.require_bp("ground_coverage_bp", ground_coverage_bp)
    reflected = ground_albedo_bp * bifaciality_bp * ground_coverage_bp
    return reflected // (4 * validation.FULL_BP * validation.FULL_BP)


def freeze_thaw_damage_index(cycles_per_year: int, years: int, moisture_bp: int) -> int:
    """Cumulative freeze-thaw stress points on seals and backsheets.

    Each wet cycle that crosses freezing works water into joints;
    dry cycles at the same count do proportionally less harm.
    """
    validation.require_range("cycles_per_year", cycles_per_year, 0, 365)
    validation.require_non_negative("years", years)
    validation.require_bp("moisture_bp", moisture_bp)
    return cycles_per_year * years * moisture_bp // validation.FULL_BP


def snow_removal_crew_size(
    area_m2: int, snow_depth_mm: int, rate_m2_per_person_day: int, deadline_days: int
) -> int:
    """People needed to clear an array before the deadline.

    Workload scales with depth against a 100 mm reference pack, and
    a fractional person still means another person on site.
    """
    validation.require_non_negative("area_m2", area_m2)
    validation.require_range("snow_depth_mm", snow_depth_mm, 0, _MAX_DEPTH_MM)
    validation.require_positive("rate_m2_per_person_day", rate_m2_per_person_day)
    validation.require_positive("deadline_days", deadline_days)
    if area_m2 == 0 or snow_depth_mm == 0:
        return 0
    effective_area = area_m2 * snow_depth_mm // _REFERENCE_CLEARING_DEPTH_MM
    return validation.ceil_div(effective_area, rate_m2_per_person_day * deadline_days)
