"""Fire separation design arithmetic: setbacks, pathways, detectors.

Areas are integer square metres, lengths integer millimetres, ratings
integer minutes, masses integer grams and shares basis points (bp,
10_000 bp is the whole roof).  Division truncates toward zero, signed
margins included.  A share of an unmeasured roof returns ``None``
(unknown).  Losses larger than the roof itself are refused with a
typed error rather than reported as a negative usable area.
"""

from __future__ import annotations

from math import isqrt

from solarline import validation
from solarline.errors import InputError

__all__ = [
    "access_pathway_area_m2",
    "combustible_load_grams_per_m2",
    "detector_count",
    "detector_spacing_mm",
    "egress_travel_margin_mm",
    "fire_rating_gap_minutes",
    "pathway_share_bp",
    "pathway_width_margin_mm",
    "rating_coverage_bp",
    "separation_distance_mm",
    "separation_zone_count",
    "setback_area_loss_m2",
    "total_heat_megajoules",
    "usable_roof_area_m2",
    "usable_share_bp",
]


def setback_area_loss_m2(perimeter_m: int, setback_mm: int) -> int:
    """Roof strip surrendered to the perimeter fire setback."""
    validation.require_non_negative("perimeter_m", perimeter_m)
    validation.require_non_negative("setback_mm", setback_mm)
    return perimeter_m * setback_mm // 1_000


def usable_roof_area_m2(roof_area: int, setback_loss: int, pathway_area: int) -> int:
    """Area left for modules once setback and access pathways are cut."""
    validation.require_non_negative("roof_area", roof_area)
    validation.require_non_negative("setback_loss", setback_loss)
    validation.require_non_negative("pathway_area", pathway_area)
    surrendered = setback_loss + pathway_area
    if surrendered > roof_area:
        raise InputError("bad_value", "setback_loss plus pathway_area exceeds roof_area")
    return roof_area - surrendered


def usable_share_bp(usable_area: int, roof_area: int) -> int | None:
    """Fraction of the roof still available to the array."""
    return validation.ratio_bp("usable_area", usable_area, "roof_area", roof_area)


def access_pathway_area_m2(length_mm: int, width_mm: int) -> int:
    """Firefighter access pathway footprint from its plan dimensions."""
    validation.require_non_negative("length_mm", length_mm)
    validation.require_non_negative("width_mm", width_mm)
    return length_mm * width_mm // 1_000_000


def pathway_share_bp(pathway_area: int, roof_area: int) -> int | None:
    """Fraction of the roof given over to access pathways."""
    return validation.ratio_bp("pathway_area", pathway_area, "roof_area", roof_area)


def pathway_width_margin_mm(actual_mm: int, required_mm: int) -> int:
    """Signed width surplus over the required pathway width."""
    validation.require_non_negative("actual_mm", actual_mm)
    validation.require_non_negative("required_mm", required_mm)
    return actual_mm - required_mm


def fire_rating_gap_minutes(provided: int, required: int) -> int:
    """Signed rating surplus; negative is short of the required minutes."""
    validation.require_non_negative("provided", provided)
    validation.require_non_negative("required", required)
    return provided - required


def rating_coverage_bp(provided: int, required: int) -> int | None:
    """Provided rating against required; unknown if none is required."""
    validation.require_non_negative("provided", provided)
    validation.require_non_negative("required", required)
    if required == 0:
        return None
    return provided * validation.FULL_BP // required


def detector_count(area_m2: int, coverage_each_m2: int) -> int:
    """Detectors to cover an area at one rated coverage each, rounded up."""
    validation.require_non_negative("area_m2", area_m2)
    validation.require_positive("coverage_each_m2", coverage_each_m2)
    return validation.ceil_div(area_m2, coverage_each_m2)


def detector_spacing_mm(coverage_each_m2: int) -> int:
    """Square-grid spacing whose cell matches one detector's coverage."""
    validation.require_positive("coverage_each_m2", coverage_each_m2)
    return isqrt(coverage_each_m2 * 1_000_000)


def separation_distance_mm(rating_minutes: int, mm_per_minute: int) -> int:
    """Separation bought by a rating at the stated millimetres a minute."""
    validation.require_non_negative("rating_minutes", rating_minutes)
    validation.require_non_negative("mm_per_minute", mm_per_minute)
    return rating_minutes * mm_per_minute


def combustible_load_grams_per_m2(mass_grams: int, area_m2: int) -> int | None:
    """Combustible mass spread over its compartment; unknown unmeasured."""
    validation.require_non_negative("mass_grams", mass_grams)
    validation.require_non_negative("area_m2", area_m2)
    if area_m2 == 0:
        return None
    return mass_grams // area_m2


def total_heat_megajoules(mass_kg: int, megajoules_per_kg: int) -> int:
    """Heat releasable by a combustible mass at its calorific value."""
    validation.require_non_negative("mass_kg", mass_kg)
    validation.require_non_negative("megajoules_per_kg", megajoules_per_kg)
    return mass_kg * megajoules_per_kg


def egress_travel_margin_mm(allowed_mm: int, actual_mm: int) -> int:
    """Signed travel distance still in hand before the egress limit."""
    validation.require_non_negative("allowed_mm", allowed_mm)
    validation.require_non_negative("actual_mm", actual_mm)
    return allowed_mm - actual_mm


def separation_zone_count(roof_length_mm: int, max_block_mm: int) -> int:
    """Fire breaks needed so no array block exceeds the maximum length."""
    validation.require_non_negative("roof_length_mm", roof_length_mm)
    validation.require_positive("max_block_mm", max_block_mm)
    if roof_length_mm == 0:
        return 0
    return validation.ceil_div(roof_length_mm, max_block_mm) - 1
