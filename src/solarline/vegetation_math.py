"""Vegetation-management arithmetic for solar PV sites.

Money is integer cents, ratios are integer basis points
(10000 bp = 100%), energy is watt-hours (Wh) where named,
heights and widths are millimetres, areas are square metres
and durations are whole days.  Signed margins stay signed.
"""

from solarline import validation
from solarline.errors import InputError

__all__ = [
    "biomass_yield_kg",
    "clearance_margin_mm",
    "days_to_shading_height",
    "fence_line_clearing_m2",
    "fire_break_width_mm",
    "grazing_stocking_head",
    "herbicide_dose_ml",
    "mowing_cost_per_hectare_cents",
    "mowing_interval_days",
    "regrowth_days",
    "root_setback_margin_mm",
    "vegetation_shading_loss_bp",
]


def days_to_shading_height(
    current_height_mm: int, shading_height_mm: int, growth_mm_per_day: int
) -> int:
    """Days until vegetation grows tall enough to shade the array.

    Growth is treated as steady, so the remaining height gap is
    divided by the daily rate and rounded up to the day shading
    begins.  Vegetation already at shading height needs no days.
    """
    validation.require_non_negative("current_height_mm", current_height_mm)
    validation.require_positive("shading_height_mm", shading_height_mm)
    validation.require_positive("growth_mm_per_day", growth_mm_per_day)
    if current_height_mm >= shading_height_mm:
        return 0
    return validation.ceil_div(shading_height_mm - current_height_mm, growth_mm_per_day)


def mowing_interval_days(growth_mm_per_day: int, allowable_growth_mm: int) -> int:
    """Whole days of growth allowed between mowing visits.

    The interval truncates: waiting the fractional extra day would
    let growth pass the allowance, so only complete days inside
    the allowance are counted.  Fast growth can yield zero days,
    signalling that mowing alone cannot hold the allowance.
    """
    validation.require_positive("growth_mm_per_day", growth_mm_per_day)
    validation.require_non_negative("allowable_growth_mm", allowable_growth_mm)
    return allowable_growth_mm // growth_mm_per_day


def clearance_margin_mm(
    panel_lower_edge_mm: int,
    vegetation_height_mm: int,
    required_clearance_mm: int,
) -> int:
    """Spare clearance under the panel edge beyond what is required.

    The required air gap is reserved first; what remains is the
    margin.  A negative margin means vegetation already intrudes
    into the required gap, by exactly that many millimetres.
    """
    validation.require_non_negative("panel_lower_edge_mm", panel_lower_edge_mm)
    validation.require_non_negative("vegetation_height_mm", vegetation_height_mm)
    validation.require_non_negative("required_clearance_mm", required_clearance_mm)
    return panel_lower_edge_mm - vegetation_height_mm - required_clearance_mm


def herbicide_dose_ml(area_m2: int, dose_ml_per_hectare: int) -> int:
    """Herbicide to mix for treating an area, in millilitres.

    The label rate is per hectare (10000 square metres).  Dosing
    rounds up so the treated area receives at least the label
    rate rather than a fraction of a millilitre less.
    """
    validation.require_non_negative("area_m2", area_m2)
    validation.require_non_negative("dose_ml_per_hectare", dose_ml_per_hectare)
    return validation.ceil_div(area_m2 * dose_ml_per_hectare, 10_000)


def grazing_stocking_head(area_m2: int, m2_per_head: int) -> int:
    """Animals an area can carry at a stated grazing allowance.

    Stocking truncates to whole animals: a fractional animal is
    not stocked, and rounding up would overgraze the sward the
    allowance exists to protect.
    """
    validation.require_non_negative("area_m2", area_m2)
    validation.require_positive("m2_per_head", m2_per_head)
    return area_m2 // m2_per_head


def vegetation_shading_loss_bp(
    shaded_panels: int, total_panels: int, severity_bp: int
) -> int | None:
    """Yield loss from vegetation shading across the array, in bp.

    Only the shaded share of panels loses output, and each shaded
    panel loses the stated severity share.  More shaded panels
    than exist is refused; an empty array leaves loss unknown.
    """
    validation.require_non_negative("shaded_panels", shaded_panels)
    validation.require_non_negative("total_panels", total_panels)
    validation.require_bp("severity_bp", severity_bp)
    if shaded_panels > total_panels:
        raise InputError("bad_value", "shaded_panels must not exceed total_panels")
    if total_panels == 0:
        return None
    return shaded_panels * severity_bp // total_panels


def fence_line_clearing_m2(fence_length_m: int, clearing_width_mm: int) -> int:
    """Area to clear along a fence line, in square metres.

    Length in metres times width in millimetres gives
    millimetre-metres, divided by a thousand for square metres.
    The result truncates, matching how a partial square metre at
    the end of a run is not separately contracted.
    """
    validation.require_non_negative("fence_length_m", fence_length_m)
    validation.require_non_negative("clearing_width_mm", clearing_width_mm)
    return fence_length_m * clearing_width_mm // 1000


def root_setback_margin_mm(
    distance_to_foundation_mm: int,
    root_spread_mm: int,
    required_buffer_mm: int,
) -> int:
    """Spare setback between root spread and a foundation.

    Roots are assumed to spread the stated distance from the plant;
    the required buffer beyond that spread is reserved, and the
    signed remainder shows how much planting room is left, or by
    how much an existing plant already encroaches.
    """
    validation.require_non_negative("distance_to_foundation_mm", distance_to_foundation_mm)
    validation.require_non_negative("root_spread_mm", root_spread_mm)
    validation.require_non_negative("required_buffer_mm", required_buffer_mm)
    return distance_to_foundation_mm - root_spread_mm - required_buffer_mm


def fire_break_width_mm(fuel_height_mm: int, slope_bp: int) -> int:
    """Width of cleared fire break needed beside the array.

    Stated model: the break is three times the fuel height, widened
    by the slope share because fire runs faster uphill.  Width
    rounds up so the cleared strip is never narrower than modelled.
    """
    validation.require_non_negative("fuel_height_mm", fuel_height_mm)
    validation.require_bp("slope_bp", slope_bp)
    return validation.ceil_div(fuel_height_mm * 3 * (10_000 + slope_bp), 10_000)


def biomass_yield_kg(area_m2: int, yield_grams_per_m2: int) -> int:
    """Cut biomass expected from an area, in whole kilograms.

    Yield per square metre is scaled by area and converted from
    grams, truncating the partial kilogram that cannot be baled
    or sold as a whole unit.
    """
    validation.require_non_negative("area_m2", area_m2)
    validation.require_non_negative("yield_grams_per_m2", yield_grams_per_m2)
    return area_m2 * yield_grams_per_m2 // 1000


def mowing_cost_per_hectare_cents(total_cost_cents: int, area_m2: int) -> int:
    """Mowing cost normalised to one hectare for contractor comparison.

    Quotes for different field sizes compare on this figure.  The
    cost is scaled by the ten thousand square metres in a hectare
    before dividing, truncating to whole cents.
    """
    validation.require_non_negative("total_cost_cents", total_cost_cents)
    validation.require_positive("area_m2", area_m2)
    return total_cost_cents * 10_000 // area_m2


def regrowth_days(cut_height_mm: int, target_height_mm: int, growth_mm_per_day: int) -> int:
    """Days for cut vegetation to regrow to a target height.

    The height gap is divided by the daily growth rate, rounding
    up to the day the target is reached.  A target at or below the
    cut height describes no regrowth and is refused as bad input.
    """
    validation.require_non_negative("cut_height_mm", cut_height_mm)
    validation.require_positive("target_height_mm", target_height_mm)
    validation.require_positive("growth_mm_per_day", growth_mm_per_day)
    if target_height_mm <= cut_height_mm:
        raise InputError("bad_value", "target_height_mm must exceed cut_height_mm")
    return validation.ceil_div(target_height_mm - cut_height_mm, growth_mm_per_day)
