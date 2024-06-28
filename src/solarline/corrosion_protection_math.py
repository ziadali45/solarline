"""Corrosion protection sizing: coatings, galvanising, cathodic duty.

Thicknesses are integer micrometres, corrosion rates integer
nanometres per year, masses integer grams, current integer milliamperes,
money integer cents and shares basis points (bp).  Division truncates
toward zero, signed remainders included, so an exhausted coating shows
negative rather than a flattering zero.  Unknown denominators return
``None``; impossible rates are refused with a typed error.
"""

from __future__ import annotations

from solarline.validation import (
    FULL_BP,
    ceil_div,
    require_non_negative,
    require_positive,
)

__all__ = [
    "anode_life_years",
    "anode_mass_grams",
    "cathodic_current_milliamps",
    "coating_cost_cents",
    "coating_life_years",
    "coating_mass_grams",
    "corrosion_allowance_um",
    "galvanising_mass_grams_per_m2",
    "galvanising_thickness_um",
    "protection_margin_bp",
    "recoat_count_over_horizon",
    "remaining_section_bp",
    "remaining_thickness_um",
    "replacement_horizon_years",
    "section_loss_bp",
]


def coating_life_years(thickness_um: int, rate_nm_per_year: int) -> int:
    """Years a coating thickness lasts at the stated corrosion rate."""
    require_non_negative("thickness_um", thickness_um)
    require_positive("rate_nm_per_year", rate_nm_per_year)
    return thickness_um * 1_000 // rate_nm_per_year


def remaining_thickness_um(initial_um: int, rate_nm_per_year: int, years: int) -> int:
    """Signed coating left after a service period; negative is bare steel."""
    require_non_negative("initial_um", initial_um)
    require_non_negative("rate_nm_per_year", rate_nm_per_year)
    require_non_negative("years", years)
    return initial_um - rate_nm_per_year * years // 1_000


def galvanising_mass_grams_per_m2(thickness_um: int) -> int:
    """Zinc areal mass at 7.14 grams per square metre per micrometre."""
    require_non_negative("thickness_um", thickness_um)
    return thickness_um * 714 // 100


def galvanising_thickness_um(mass_per_m2: int) -> int:
    """Zinc thickness a measured areal mass corresponds to."""
    require_non_negative("mass_per_m2", mass_per_m2)
    return mass_per_m2 * 100 // 714


def coating_mass_grams(area_m2: int, mass_per_m2: int) -> int:
    """Whole-structure coating mass from its areal weight."""
    require_non_negative("area_m2", area_m2)
    require_non_negative("mass_per_m2", mass_per_m2)
    return area_m2 * mass_per_m2


def cathodic_current_milliamps(area_m2: int, density_ma_per_m2: int) -> int:
    """Protection current a buried or immersed area draws."""
    require_non_negative("area_m2", area_m2)
    require_non_negative("density_ma_per_m2", density_ma_per_m2)
    return area_m2 * density_ma_per_m2


def anode_mass_grams(current_ma: int, years: int, capacity_ah_per_kg: int) -> int:
    """Sacrificial anode mass for a current drawn over a design life."""
    require_non_negative("current_ma", current_ma)
    require_non_negative("years", years)
    require_positive("capacity_ah_per_kg", capacity_ah_per_kg)
    return current_ma * 8_760 * years // capacity_ah_per_kg


def anode_life_years(mass_grams: int, current_ma: int, capacity_ah_per_kg: int) -> int:
    """Years an installed anode mass sustains the protection current."""
    require_non_negative("mass_grams", mass_grams)
    require_positive("current_ma", current_ma)
    require_positive("capacity_ah_per_kg", capacity_ah_per_kg)
    return mass_grams * capacity_ah_per_kg // (current_ma * 8_760)


def replacement_horizon_years(coating_life: int, anode_life: int) -> int:
    """First protection renewal due, whichever system runs out sooner."""
    require_non_negative("coating_life", coating_life)
    require_non_negative("anode_life", anode_life)
    return coating_life if coating_life < anode_life else anode_life


def corrosion_allowance_um(rate_nm_per_year: int, design_years: int) -> int:
    """Extra steel thickness sacrificed over the design life."""
    require_non_negative("rate_nm_per_year", rate_nm_per_year)
    require_non_negative("design_years", design_years)
    return rate_nm_per_year * design_years // 1_000


def section_loss_bp(loss_um: int, original_um: int) -> int | None:
    """Share of a section corroded away; unknown with no original size."""
    require_non_negative("loss_um", loss_um)
    require_non_negative("original_um", original_um)
    if original_um == 0:
        return None
    return loss_um * FULL_BP // original_um


def remaining_section_bp(loss_um: int, original_um: int) -> int | None:
    """Signed section share left; negative once loss exceeds the member."""
    require_non_negative("loss_um", loss_um)
    require_non_negative("original_um", original_um)
    if original_um == 0:
        return None
    left = original_um - loss_um
    if left < 0:
        return -((-left) * FULL_BP // original_um)
    return left * FULL_BP // original_um


def coating_cost_cents(area_m2: int, cents_per_m2: int) -> int:
    """Coating supply-and-apply cost over a structure's area."""
    require_non_negative("area_m2", area_m2)
    require_non_negative("cents_per_m2", cents_per_m2)
    return area_m2 * cents_per_m2


def recoat_count_over_horizon(horizon_years: int, coating_life: int) -> int:
    """Recoats after the first application inside a planning horizon."""
    require_non_negative("horizon_years", horizon_years)
    require_positive("coating_life", coating_life)
    if horizon_years == 0:
        return 0
    return ceil_div(horizon_years, coating_life) - 1


def protection_margin_bp(provided_life: int, required_life: int) -> int | None:
    """Signed life headroom over the required protection period."""
    require_non_negative("provided_life", provided_life)
    require_non_negative("required_life", required_life)
    if required_life == 0:
        return None
    surplus = provided_life - required_life
    sign = -1 if surplus < 0 else 1
    return sign * (abs(surplus) * FULL_BP // required_life)
