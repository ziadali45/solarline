"""Asset lifecycle arithmetic: remaining life, replacement, residual.

Money is integer cents, shares are basis points (bp, 10_000 bp is
100%), capacity is watts and ages and lives are whole days or years
as named.  Remaining life and warranty cover stay signed: an asset
past its design life or out of warranty reports negative days, the
overdue amount, rather than a clamped zero.  Book value follows
straight-line depreciation to a stated residual and refuses an age
past the depreciable life, where the premise no longer holds.  A
per-year average over no elapsed years is unknown (``None``), and
contradictions such as a residual above the purchase price are
refused with a typed error, never corrected silently.
"""

from __future__ import annotations

from solarline import errors, validation

__all__ = [
    "annual_depreciation_cents",
    "capacity_retention_bp",
    "degraded_capacity_w",
    "end_of_life_year",
    "life_consumed_bp",
    "lifecycle_cost_cents",
    "maintenance_cost_per_year_cents",
    "remaining_useful_life_days",
    "replacement_funding_gap_cents",
    "replacement_funding_progress_bp",
    "replacement_reserve_per_year_cents",
    "residual_value_cents",
    "straight_line_book_value_cents",
    "warranty_coverage_bp",
    "warranty_remaining_days",
]


def remaining_useful_life_days(design_life_days: int, age_days: int) -> int:
    """Signed days of design life left; negative is days overdue."""
    validation.require_positive("design_life_days", design_life_days)
    validation.require_non_negative("age_days", age_days)
    return design_life_days - age_days


def life_consumed_bp(age_days: int, design_life_days: int) -> int:
    """Share of design life used; above 10_000 bp is past design."""
    validation.require_non_negative("age_days", age_days)
    validation.require_positive("design_life_days", design_life_days)
    return age_days * validation.FULL_BP // design_life_days


def residual_value_cents(original_cost_cents: int, residual_bp: int) -> int:
    """End-of-life worth as a stated share of the original cost."""
    validation.require_non_negative("original_cost_cents", original_cost_cents)
    validation.require_bp("residual_bp", residual_bp)
    return original_cost_cents * residual_bp // validation.FULL_BP


def _depreciable_cents(original_cost_cents: int, residual_cents: int) -> int:
    """Cost that depreciation may write off, residual excluded."""
    validation.require_non_negative("original_cost_cents", original_cost_cents)
    validation.require_non_negative("residual_cents", residual_cents)
    if residual_cents > original_cost_cents:
        raise errors.InputError("bad_value", "residual_cents must not exceed original_cost_cents")
    return original_cost_cents - residual_cents


def straight_line_book_value_cents(
    original_cost_cents: int, residual_cents: int, age_days: int, life_days: int
) -> int:
    """Book value depreciating evenly from cost down to residual.

    An age past the depreciable life is refused: beyond it the asset
    stands at residual, which is a different question with its own
    answer, not this formula extrapolated below the floor.
    """
    depreciable = _depreciable_cents(original_cost_cents, residual_cents)
    validation.require_non_negative("age_days", age_days)
    validation.require_positive("life_days", life_days)
    if age_days > life_days:
        raise errors.InputError("bad_value", "age_days must not exceed life_days")
    return original_cost_cents - depreciable * age_days // life_days


def annual_depreciation_cents(
    original_cost_cents: int, residual_cents: int, life_years: int
) -> int:
    """One year's straight-line depreciation charge."""
    depreciable = _depreciable_cents(original_cost_cents, residual_cents)
    validation.require_positive("life_years", life_years)
    return depreciable // life_years


def replacement_reserve_per_year_cents(
    replacement_cost_cents: int, residual_cents: int, remaining_years: int
) -> int:
    """Yearly saving that funds replacement, rounded up, never short.

    The old asset's residual offsets the new one's cost; a residual
    above that cost would fund more than replacement and is refused.
    """
    validation.require_non_negative("replacement_cost_cents", replacement_cost_cents)
    validation.require_non_negative("residual_cents", residual_cents)
    validation.require_positive("remaining_years", remaining_years)
    if residual_cents > replacement_cost_cents:
        raise errors.InputError(
            "bad_value", "residual_cents must not exceed replacement_cost_cents"
        )
    return validation.ceil_div(replacement_cost_cents - residual_cents, remaining_years)


def replacement_funding_gap_cents(required_cents: int, saved_cents: int) -> int:
    """Signed shortfall to the replacement fund; negative is surplus."""
    validation.require_non_negative("required_cents", required_cents)
    validation.require_non_negative("saved_cents", saved_cents)
    return required_cents - saved_cents


def replacement_funding_progress_bp(saved_cents: int, required_cents: int) -> int | None:
    """Fund saved against fund required; over-funding exceeds 10_000."""
    validation.require_non_negative("saved_cents", saved_cents)
    validation.require_non_negative("required_cents", required_cents)
    if required_cents == 0:
        return None
    return saved_cents * validation.FULL_BP // required_cents


def warranty_remaining_days(warranty_days: int, age_days: int) -> int:
    """Signed warranty days left; negative is days out of warranty."""
    validation.require_positive("warranty_days", warranty_days)
    validation.require_non_negative("age_days", age_days)
    return warranty_days - age_days


def warranty_coverage_bp(age_days: int, warranty_days: int) -> int:
    """Signed share of the warranty term still to run.

    Negative once the warranty has expired, truncating toward zero
    so the expired share is not overstated by a rounding step.
    """
    validation.require_non_negative("age_days", age_days)
    validation.require_positive("warranty_days", warranty_days)
    remaining = warranty_days - age_days
    if remaining >= 0:
        return remaining * validation.FULL_BP // warranty_days
    return -((-remaining) * validation.FULL_BP // warranty_days)


def degraded_capacity_w(nameplate_w: int, annual_degradation_bp: int, years: int) -> int:
    """Capacity after compounding yearly degradation, year by year.

    Each year degrades the capacity the previous year left, so the
    loss shrinks as the asset does; a flat share of nameplate would
    overstate late-life loss.
    """
    validation.require_non_negative("nameplate_w", nameplate_w)
    validation.require_bp("annual_degradation_bp", annual_degradation_bp)
    validation.require_non_negative("years", years)
    capacity_w = nameplate_w
    for _ in range(years):
        capacity_w = capacity_w * (validation.FULL_BP - annual_degradation_bp) // validation.FULL_BP
    return capacity_w


def capacity_retention_bp(current_w: int, nameplate_w: int) -> int | None:
    """Share of nameplate capacity still delivered; unknown at zero."""
    return validation.ratio_bp("current_w", current_w, "nameplate_w", nameplate_w)


def maintenance_cost_per_year_cents(total_maintenance_cents: int, age_years: int) -> int | None:
    """Maintenance spend per elapsed year; unknown in the first year."""
    validation.require_non_negative("total_maintenance_cents", total_maintenance_cents)
    validation.require_non_negative("age_years", age_years)
    if age_years == 0:
        return None
    return total_maintenance_cents // age_years


def lifecycle_cost_cents(
    purchase_cents: int,
    maintenance_cents: int,
    disposal_cents: int,
    residual_cents: int,
) -> int:
    """Signed whole-life cost: buy, maintain, dispose, less residual.

    A residual above every cost is a net gain and stays negative
    rather than being floored at a tidy zero.
    """
    validation.require_non_negative("purchase_cents", purchase_cents)
    validation.require_non_negative("maintenance_cents", maintenance_cents)
    validation.require_non_negative("disposal_cents", disposal_cents)
    validation.require_non_negative("residual_cents", residual_cents)
    return purchase_cents + maintenance_cents + disposal_cents - residual_cents


def end_of_life_year(install_year: int, life_years: int) -> int:
    """Calendar year the design life runs out, for replacement plans."""
    validation.require_range("install_year", install_year, 1900, 2200)
    validation.require_positive("life_years", life_years)
    return install_year + life_years
