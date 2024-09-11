"""Corrosion and coating-life arithmetic in exact integer units.

Coating and section thickness are micrometres (um), salt deposition is
milligrams per square metre per day, electrode potentials are signed
millivolts and cathodic current is milliamps.  Shares are basis points
(bp, 10_000 bp is 100%), money is cents, areas are square metres and
durations are whole years or days.  A ratio whose denominator is
absent returns ``None`` -- unknown -- rather than a fabricated zero.
Overdue coating life stays signed and negative; nothing is clamped
to a scale, so a projection past the rust scale is refused instead.
"""

from __future__ import annotations

from solarline import errors, validation

__all__ = [
    "cathodic_protection_current_ma",
    "coating_cost_cents_per_m2",
    "coating_life_remaining_years",
    "corrosion_allowance_consumed_bp",
    "corrosion_inspection_interval_days",
    "corrosion_rate_um_per_year",
    "fastener_replacement_count",
    "galvanic_risk_index",
    "repaint_interval_years",
    "rust_grade_after_years",
    "salt_deposition_class",
    "section_loss_bp",
]

_MAX_THICKNESS_UM = 100_000
_MAX_RUST_GRADE = 5
_MAX_SERVICE_YEARS = 50
# Salt classes follow the usual airborne-salinity bands, mg/m2/day.
_SALT_CLASS_LIMITS_MG = (5, 20, 60, 300)


def _require_thickness(field: str, value: int) -> int:
    """Refuse a thickness beyond any coating or light section."""
    return validation.require_range(field, value, 0, _MAX_THICKNESS_UM)


def coating_life_remaining_years(coating_um: int, minimum_um: int, loss_um_per_year: int) -> int:
    """Signed years until the coating thins to its protective minimum.

    Negative means the minimum is already breached and the repaint
    is overdue by that many years at the measured loss rate.
    """
    _require_thickness("coating_um", coating_um)
    _require_thickness("minimum_um", minimum_um)
    validation.require_positive("loss_um_per_year", loss_um_per_year)
    return (coating_um - minimum_um) // loss_um_per_year


def corrosion_rate_um_per_year(initial_um: int, current_um: int, years: int) -> int:
    """Metal lost per year between two thickness surveys.

    A section that gained thickness is a survey error, not negative
    corrosion, so it is refused rather than averaged away.
    """
    _require_thickness("initial_um", initial_um)
    _require_thickness("current_um", current_um)
    validation.require_positive("years", years)
    if current_um > initial_um:
        raise errors.InputError("bad_value", "current_um must not exceed initial_um")
    return (initial_um - current_um) // years


def galvanic_risk_index(
    anode_potential_mv: int, cathode_potential_mv: int, cathode_area_ratio_bp: int
) -> int:
    """Galvanic drive between joined metals, weighted by area ratio.

    A small anode feeding a large cathode corrodes fastest, so the
    potential gap is scaled by how much cathode it must supply.
    """
    validation.require_range("anode_potential_mv", anode_potential_mv, -2_000, 2_000)
    validation.require_range("cathode_potential_mv", cathode_potential_mv, -2_000, 2_000)
    validation.require_bp("cathode_area_ratio_bp", cathode_area_ratio_bp, maximum=100_000)
    gap_mv = cathode_potential_mv - anode_potential_mv
    if gap_mv < 0:
        raise errors.InputError(
            "bad_value", "cathode_potential_mv must not be below anode_potential_mv"
        )
    return gap_mv * cathode_area_ratio_bp // (validation.FULL_BP * 10)


def salt_deposition_class(deposition_mg_per_m2_day: int) -> int:
    """Airborne salinity class 0-4 from measured salt fall.

    The bands separate inland sites from surf-zone sites, which is
    what drives coating specification and washing frequency.
    """
    validation.require_non_negative("deposition_mg_per_m2_day", deposition_mg_per_m2_day)
    for grade, limit in enumerate(_SALT_CLASS_LIMITS_MG):
        if deposition_mg_per_m2_day < limit:
            return grade
    return len(_SALT_CLASS_LIMITS_MG)


def repaint_interval_years(
    coating_um: int, target_minimum_um: int, loss_um_per_year: int, safety_bp: int
) -> int:
    """Years between repaints, keeping a safety share of the coating.

    Only the thickness above target, less the safety share, may be
    spent before the next coat is due.
    """
    _require_thickness("coating_um", coating_um)
    _require_thickness("target_minimum_um", target_minimum_um)
    validation.require_positive("loss_um_per_year", loss_um_per_year)
    validation.require_bp("safety_bp", safety_bp)
    if coating_um <= target_minimum_um:
        raise errors.InputError(
            "bad_value", "coating_um must exceed target_minimum_um to plan an interval"
        )
    spendable_um = (coating_um - target_minimum_um) * (validation.FULL_BP - safety_bp)
    return spendable_um // (validation.FULL_BP * loss_um_per_year)


def section_loss_bp(original_um: int, remaining_um: int) -> int | None:
    """Share of the original section already lost to corrosion.

    No original section means the share is unknown, not zero; more
    metal than was built is a measurement contradiction.
    """
    _require_thickness("original_um", original_um)
    _require_thickness("remaining_um", remaining_um)
    if remaining_um > original_um:
        raise errors.InputError("bad_value", "remaining_um must not exceed original_um")
    return validation.ratio_bp("lost_um", original_um - remaining_um, "original_um", original_um)


def cathodic_protection_current_ma(
    protected_area_m2: int, current_density_ma_per_m2: int, coating_breakdown_bp: int
) -> int:
    """Rectifier current for buried or immersed steelwork.

    Intact coating needs almost no current, so demand scales with
    the share of coating that has broken down to bare metal.
    """
    validation.require_non_negative("protected_area_m2", protected_area_m2)
    validation.require_range("current_density_ma_per_m2", current_density_ma_per_m2, 0, 500)
    validation.require_bp("coating_breakdown_bp", coating_breakdown_bp)
    bare_demand = protected_area_m2 * current_density_ma_per_m2
    return bare_demand * coating_breakdown_bp // validation.FULL_BP


def rust_grade_after_years(initial_grade: int, years: int, progression_bp_per_year: int) -> int:
    """Visual rust grade after years of progression at a stated rate.

    Grades run 0 (clean) to 5 (through-rusted).  A projection past
    the top of the scale is refused, not silently pinned to it.
    """
    validation.require_range("initial_grade", initial_grade, 0, _MAX_RUST_GRADE)
    validation.require_range("years", years, 0, _MAX_SERVICE_YEARS)
    validation.require_bp("progression_bp_per_year", progression_bp_per_year)
    grade = initial_grade + years * progression_bp_per_year // validation.FULL_BP
    if grade > _MAX_RUST_GRADE:
        raise errors.InputError("bad_value", "projected rust grade exceeds the 0-5 scale")
    return grade


def fastener_replacement_count(
    total_fasteners: int, failure_rate_bp_per_year: int, years: int
) -> int:
    """Fasteners expected to need replacement over a service period.

    Failures compound on the survivors each year, so the count is
    built year by year rather than as a flat share of the total.
    """
    validation.require_non_negative("total_fasteners", total_fasteners)
    validation.require_bp("failure_rate_bp_per_year", failure_rate_bp_per_year)
    validation.require_range("years", years, 0, _MAX_SERVICE_YEARS)
    survivors = total_fasteners
    for _year in range(years):
        survivors = (
            survivors * (validation.FULL_BP - failure_rate_bp_per_year) // validation.FULL_BP
        )
    return total_fasteners - survivors


def corrosion_allowance_consumed_bp(allowance_um: int, consumed_um: int) -> int | None:
    """Share of the sacrificial corrosion allowance already spent.

    No allowance and no consumption is unknown rather than healthy;
    spending past the allowance is refused by the ratio itself.
    """
    _require_thickness("allowance_um", allowance_um)
    _require_thickness("consumed_um", consumed_um)
    return validation.ratio_bp("consumed_um", consumed_um, "allowance_um", allowance_um)


def corrosion_inspection_interval_days(risk_index: int, base_interval_days: int) -> int:
    """Days between corrosion inspections, tightened by risk.

    The interval shrinks hyperbolically: doubling an already high
    risk shortens the gap less than the first rise from baseline.
    """
    validation.require_range("risk_index", risk_index, 0, 1_000)
    validation.require_positive("base_interval_days", base_interval_days)
    return base_interval_days * 100 // (100 + risk_index)


def coating_cost_cents_per_m2(
    material_cents_per_litre: int,
    coverage_m2_per_litre_x10: int,
    labour_cents_per_m2: int,
    coats: int,
) -> int:
    """Applied coating cost per square metre, material plus labour.

    Coverage is tenths of a square metre per litre; material per
    coat rounds up, since part-litres are still bought whole.
    """
    validation.require_non_negative("material_cents_per_litre", material_cents_per_litre)
    validation.require_positive("coverage_m2_per_litre_x10", coverage_m2_per_litre_x10)
    validation.require_non_negative("labour_cents_per_m2", labour_cents_per_m2)
    validation.require_range("coats", coats, 1, 10)
    material_per_coat = validation.ceil_div(
        material_cents_per_litre * 10, coverage_m2_per_litre_x10
    )
    return coats * material_per_coat + labour_cents_per_m2
