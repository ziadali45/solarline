"""Panel and battery degradation arithmetic in exact integer units.

Rates and shares are basis points (bp, 10_000 bp is 100%), power is watts
and energy is watt-hours.  Degradation is modelled linearly unless a
function says otherwise, because warranty terms are written that way and
a linear model never flatters an ageing fleet.  A figure whose
denominator is absent, or an event that will never happen at the stated
rate, returns ``None`` -- unknown -- rather than a fabricated zero.
Temperatures are whole degrees Celsius and years are whole years, so
every result is reproducible by hand from the inputs.
"""

from __future__ import annotations

from solarline.errors import InputError
from solarline.validation import require_bp, require_non_negative, require_positive

__all__ = [
    "battery_capacity_fade_bp",
    "battery_remaining_capacity_wh",
    "degradation_adjusted_lifetime_yield_wh",
    "degradation_shortfall_bp",
    "end_of_life_year",
    "first_year_remaining_bp",
    "light_induced_degradation_bp",
    "linear_degradation_bp",
    "remaining_capacity_bp",
    "remaining_capacity_w",
    "replacement_year",
    "temperature_accelerated_degradation_bp",
    "warranty_output_floor_met",
]

_FULL_BP = 10_000
_REFERENCE_CELL_TEMP_C = 25
_MIN_CELL_TEMP_C = -40
_MAX_CELL_TEMP_C = 120
# Above the reference temperature the ageing rate roughly doubles for
# every further ten degrees, expressed here as a linear bp multiplier.
_ACCELERATION_BP_PER_DEGREE_C = 1_000


def _require_range(field: str, value: int, minimum: int, maximum: int) -> int:
    """Refuse a signed reading outside the band the model covers."""
    if value < minimum or value > maximum:
        raise InputError(
            "bad_value",
            f"{field} must be between {minimum} and {maximum}",
        )
    return value


def _ceil_div(numerator: int, denominator: int) -> int:
    """Divide rounding up, so a threshold year is never understated."""
    return -(-numerator // denominator)


def linear_degradation_bp(annual_rate_bp: int, years: int) -> int:
    """Accumulate a constant annual rate, capped at total loss."""
    require_bp("annual_rate_bp", annual_rate_bp)
    require_non_negative("years", years)
    accumulated_bp = annual_rate_bp * years
    if accumulated_bp > _FULL_BP:
        return _FULL_BP
    return accumulated_bp


def remaining_capacity_bp(annual_rate_bp: int, years: int) -> int:
    """Share of nameplate still available after linear degradation."""
    require_bp("annual_rate_bp", annual_rate_bp)
    require_non_negative("years", years)
    return _FULL_BP - linear_degradation_bp(annual_rate_bp, years)


def remaining_capacity_w(nameplate_w: int, annual_rate_bp: int, years: int) -> int:
    """Watts still available from a nameplate after degradation."""
    require_positive("nameplate_w", nameplate_w)
    require_bp("annual_rate_bp", annual_rate_bp)
    require_non_negative("years", years)
    remaining_bp = remaining_capacity_bp(annual_rate_bp, years)
    return nameplate_w * remaining_bp // _FULL_BP


def warranty_output_floor_met(
    nameplate_w: int,
    measured_w: int,
    warranty_floor_bp: int,
) -> bool:
    """Judge measured output against the warranted share of nameplate."""
    require_positive("nameplate_w", nameplate_w)
    require_non_negative("measured_w", measured_w)
    require_bp("warranty_floor_bp", warranty_floor_bp)
    if measured_w > nameplate_w:
        raise InputError("bad_value", "measured_w must not exceed nameplate_w")
    # Cross-multiply instead of dividing, so a panel exactly on the
    # floor passes and no rounding can move the boundary.
    return measured_w * _FULL_BP >= nameplate_w * warranty_floor_bp


def temperature_accelerated_degradation_bp(
    base_annual_rate_bp: int,
    mean_cell_temp_c: int,
) -> int:
    """Scale the ageing rate for sustained heat above the reference."""
    require_bp("base_annual_rate_bp", base_annual_rate_bp)
    _require_range(
        "mean_cell_temp_c",
        mean_cell_temp_c,
        _MIN_CELL_TEMP_C,
        _MAX_CELL_TEMP_C,
    )
    excess_degrees = mean_cell_temp_c - _REFERENCE_CELL_TEMP_C
    if excess_degrees <= 0:
        return base_annual_rate_bp
    multiplier_bp = _FULL_BP + excess_degrees * _ACCELERATION_BP_PER_DEGREE_C
    accelerated_bp = base_annual_rate_bp * multiplier_bp // _FULL_BP
    if accelerated_bp > _FULL_BP:
        return _FULL_BP
    return accelerated_bp


def battery_capacity_fade_bp(
    cycles_completed: int,
    rated_cycles: int,
    end_of_life_fade_bp: int,
) -> int | None:
    """Fade share earned by cycling, unknown without a cycle rating."""
    require_non_negative("cycles_completed", cycles_completed)
    require_non_negative("rated_cycles", rated_cycles)
    require_bp("end_of_life_fade_bp", end_of_life_fade_bp)
    if rated_cycles == 0:
        return None
    fade_bp = cycles_completed * end_of_life_fade_bp // rated_cycles
    if fade_bp > _FULL_BP:
        return _FULL_BP
    return fade_bp


def battery_remaining_capacity_wh(
    nameplate_wh: int,
    cycles_completed: int,
    rated_cycles: int,
    end_of_life_fade_bp: int,
) -> int | None:
    """Usable watt-hours left, unknown without a cycle rating."""
    require_positive("nameplate_wh", nameplate_wh)
    fade_bp = battery_capacity_fade_bp(
        cycles_completed,
        rated_cycles,
        end_of_life_fade_bp,
    )
    if fade_bp is None:
        return None
    return nameplate_wh * (_FULL_BP - fade_bp) // _FULL_BP


def end_of_life_year(
    install_year: int,
    annual_rate_bp: int,
    end_of_life_degradation_bp: int,
) -> int | None:
    """Year degradation first reaches the end-of-life threshold."""
    require_positive("install_year", install_year)
    require_bp("annual_rate_bp", annual_rate_bp)
    require_bp("end_of_life_degradation_bp", end_of_life_degradation_bp)
    if end_of_life_degradation_bp == 0:
        raise InputError(
            "bad_value",
            "end_of_life_degradation_bp must be positive",
        )
    if annual_rate_bp == 0:
        return None
    years_needed = _ceil_div(end_of_life_degradation_bp, annual_rate_bp)
    return install_year + years_needed


def replacement_year(
    install_year: int,
    annual_rate_bp: int,
    minimum_remaining_bp: int,
    horizon_years: int,
) -> int | None:
    """Year output first falls below the floor, within the horizon."""
    require_positive("install_year", install_year)
    require_bp("annual_rate_bp", annual_rate_bp)
    require_bp("minimum_remaining_bp", minimum_remaining_bp)
    require_non_negative("horizon_years", horizon_years)
    degradation_allowed_bp = _FULL_BP - minimum_remaining_bp
    if degradation_allowed_bp == 0:
        return install_year
    if annual_rate_bp == 0:
        return None
    # Strictly below the floor needs one bp past the allowance.
    years_needed = _ceil_div(degradation_allowed_bp + 1, annual_rate_bp)
    if years_needed > horizon_years:
        return None
    return install_year + years_needed


def degradation_adjusted_lifetime_yield_wh(
    first_year_yield_wh: int,
    annual_rate_bp: int,
    years: int,
) -> int:
    """Sum yearly yield as each year starts from a degraded panel."""
    require_non_negative("first_year_yield_wh", first_year_yield_wh)
    require_bp("annual_rate_bp", annual_rate_bp)
    require_non_negative("years", years)
    total_wh = 0
    for year_index in range(years):
        remaining_bp = remaining_capacity_bp(annual_rate_bp, year_index)
        total_wh += first_year_yield_wh * remaining_bp // _FULL_BP
    return total_wh


def light_induced_degradation_bp(
    stabilised_lid_bp: int,
    exposure_days: int,
    stabilisation_days: int,
) -> int | None:
    """LID accrued so far, unknown without a stabilisation period."""
    require_bp("stabilised_lid_bp", stabilised_lid_bp)
    require_non_negative("exposure_days", exposure_days)
    require_non_negative("stabilisation_days", stabilisation_days)
    if stabilisation_days == 0:
        return None
    counted_days = exposure_days
    if counted_days > stabilisation_days:
        counted_days = stabilisation_days
    return stabilised_lid_bp * counted_days // stabilisation_days


def first_year_remaining_bp(lid_bp: int, annual_rate_bp: int) -> int:
    """Share left after LID and one year of ordinary degradation."""
    require_bp("lid_bp", lid_bp)
    require_bp("annual_rate_bp", annual_rate_bp)
    after_lid_bp = _FULL_BP - lid_bp
    after_year_bp = _FULL_BP - annual_rate_bp
    # The two losses compound on what remains; adding them would
    # double-count the overlap and understate first-year output.
    return after_lid_bp * after_year_bp // _FULL_BP


def degradation_shortfall_bp(
    measured_remaining_bp: int,
    expected_remaining_bp: int,
) -> int:
    """Excess degradation beyond expectation, never negative."""
    require_bp("measured_remaining_bp", measured_remaining_bp)
    require_bp("expected_remaining_bp", expected_remaining_bp)
    if measured_remaining_bp >= expected_remaining_bp:
        return 0
    return expected_remaining_bp - measured_remaining_bp
