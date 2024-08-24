"""Yield arithmetic: exact integer watt-hours and basis points.

Estimates state their losses explicitly. A shading or system loss is
applied as basis points of the gross figure, truncated toward zero
only at the final integer watt-hour, never silently rounded up.
"""

from __future__ import annotations

from solarline import validation
from solarline.errors import InputError


def apply_loss_bp(gross_wh: int, loss_bp: int) -> int:
    """Net energy after a basis-point loss."""
    validation.require_non_negative("gross_wh", gross_wh)
    if not 0 <= loss_bp <= 10000:
        raise InputError("bad_value", "loss_bp must be between 0 and 10000")
    return gross_wh * (10000 - loss_bp) // 10000


def annual_yield_wh(
    capacity_w: int,
    specific_yield_wh_per_w: int,
    shading_loss_bp: int,
    system_loss_bp: int,
) -> int:
    """Annual yield from capacity, specific yield and stated losses."""
    validation.require_positive("capacity_w", capacity_w)
    validation.require_positive("specific_yield_wh_per_w", specific_yield_wh_per_w)
    gross = capacity_w * specific_yield_wh_per_w
    return apply_loss_bp(apply_loss_bp(gross, shading_loss_bp), system_loss_bp)


def performance_ratio_bp(actual_wh: int, expected_wh: int) -> int:
    """Actual over expected yield in basis points; expected must exist."""
    validation.require_non_negative("actual_wh", actual_wh)
    validation.require_positive("expected_wh", expected_wh)
    return actual_wh * 10000 // expected_wh


def capacity_factor_bp(annual_yield_wh_value: int, capacity_w: int) -> int:
    """Share of the theoretical maximum (capacity times 8760 hours)."""
    validation.require_non_negative("annual_yield_wh", annual_yield_wh_value)
    validation.require_positive("capacity_w", capacity_w)
    return annual_yield_wh_value * 10000 // (capacity_w * 8760)


def degraded_yield_wh(first_year_wh: int, degradation_bp: int, year: int) -> int:
    """Yield in a later year under compounding annual degradation."""
    validation.require_non_negative("first_year_wh", first_year_wh)
    if not 0 <= degradation_bp <= 10000:
        raise InputError("bad_value", "degradation_bp must be between 0 and 10000")
    validation.require_positive("year", year)
    result = first_year_wh
    for _ in range(year - 1):
        result = apply_loss_bp(result, degradation_bp)
    return result


def lifetime_yield_wh(first_year_wh: int, degradation_bp: int, years: int) -> int:
    """Sum of degraded annual yields over the stated horizon."""
    validation.require_positive("years", years)
    total = 0
    current = first_year_wh
    for index in range(years):
        if index:
            current = apply_loss_bp(current, degradation_bp)
        total += current
    return total


def co2_avoided_grams(yield_wh: int, grid_grams_per_kwh: int) -> int:
    """Avoided emissions at a stated grid intensity."""
    validation.require_non_negative("yield_wh", yield_wh)
    validation.require_non_negative("grid_grams_per_kwh", grid_grams_per_kwh)
    return yield_wh * grid_grams_per_kwh // 1000


def panels_needed(capacity_w: int, panel_w: int) -> int:
    """Whole panels to reach at least the target capacity."""
    validation.require_positive("capacity_w", capacity_w)
    validation.require_positive("panel_w", panel_w)
    return -(-capacity_w // panel_w)


def area_needed_m2(panels: int, panel_area_cm2: int) -> int:
    """Roof area for a panel count, rounded up to whole square metres."""
    validation.require_non_negative("panels", panels)
    validation.require_positive("panel_area_cm2", panel_area_cm2)
    return -(-(panels * panel_area_cm2) // 10000)
