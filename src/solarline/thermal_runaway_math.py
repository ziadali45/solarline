"""Thermal runaway protection arithmetic for solar PV operations.

Money is integer cents, ratios are integer basis points
(10000 bp = 100%), power is integer watts and energy is
integer watt-hours.  Figures describe the battery enclosure;
signed margins stay signed and unknown shares are None.
"""

from solarline import errors, validation

__all__ = [
    "thermal_runaway_area_capacity_watts",
    "thermal_runaway_cost_per_kw_cents",
    "thermal_runaway_days_to_threshold",
    "thermal_runaway_energy_after_loss_wh",
    "thermal_runaway_gross_required_watts",
    "thermal_runaway_headroom_watts",
    "thermal_runaway_interval_days",
    "thermal_runaway_loss_wh",
    "thermal_runaway_payback_months",
    "thermal_runaway_share_loss_bp",
    "thermal_runaway_units_required",
    "thermal_runaway_utilisation_bp",
]


def thermal_runaway_headroom_watts(
    runaway_capacity_watts: int, runaway_committed_watts: int, runaway_reserve_watts: int
) -> int:
    """Spare enclosure volume after commitments and reserve for the battery enclosure."""
    validation.require_non_negative_fields(
        runaway_capacity_watts=runaway_capacity_watts,
        runaway_committed_watts=runaway_committed_watts,
        runaway_reserve_watts=runaway_reserve_watts,
    )
    return runaway_capacity_watts - runaway_committed_watts - runaway_reserve_watts


def thermal_runaway_utilisation_bp(
    runaway_used_watts: int, runaway_capacity_watts: int
) -> int | None:
    """Share of enclosure volume in use by the battery enclosure, in basis points."""
    validation.require_non_negative_fields(
        runaway_used_watts=runaway_used_watts,
        runaway_capacity_watts=runaway_capacity_watts,
    )
    return validation.ratio_bp(
        "runaway_used_watts", runaway_used_watts, "runaway_capacity_watts", runaway_capacity_watts
    )


def thermal_runaway_units_required(runaway_target_watts: int, runaway_unit_watts: int) -> int:
    """Whole units of battery enclosure needed to reach a watt target."""
    validation.require_non_negative("runaway_target_watts", runaway_target_watts)
    validation.require_positive("runaway_unit_watts", runaway_unit_watts)
    return validation.ceil_div(runaway_target_watts, runaway_unit_watts)


def thermal_runaway_energy_after_loss_wh(runaway_gross_wh: int, runaway_loss_bp: int) -> int:
    """Net watt-hours from the battery enclosure after a stated loss share."""
    validation.require_non_negative("runaway_gross_wh", runaway_gross_wh)
    validation.require_bp("runaway_loss_bp", runaway_loss_bp)
    return runaway_gross_wh * (validation.FULL_BP - runaway_loss_bp) // validation.FULL_BP


def thermal_runaway_loss_wh(runaway_gross_wh: int, runaway_loss_bp: int) -> int:
    """Watt-hours lost by the battery enclosure at a stated loss share."""
    validation.require_non_negative("runaway_gross_wh", runaway_gross_wh)
    validation.require_bp("runaway_loss_bp", runaway_loss_bp)
    return runaway_gross_wh * runaway_loss_bp // validation.FULL_BP


def thermal_runaway_days_to_threshold(
    runaway_current_units: int, runaway_threshold_units: int, runaway_units_per_day: int
) -> int:
    """Days until the battery enclosure reaches a stated threshold."""
    validation.require_non_negative("runaway_current_units", runaway_current_units)
    validation.require_positive_fields(
        runaway_threshold_units=runaway_threshold_units,
        runaway_units_per_day=runaway_units_per_day,
    )
    if runaway_current_units >= runaway_threshold_units:
        return 0
    return validation.ceil_div(
        runaway_threshold_units - runaway_current_units, runaway_units_per_day
    )


def thermal_runaway_interval_days(runaway_units_per_day: int, runaway_allowable_units: int) -> int:
    """Whole days the battery enclosure stays inside an allowance."""
    validation.require_positive("runaway_units_per_day", runaway_units_per_day)
    validation.require_non_negative("runaway_allowable_units", runaway_allowable_units)
    return runaway_allowable_units // runaway_units_per_day


def thermal_runaway_cost_per_kw_cents(runaway_total_cents: int, runaway_capacity_watts: int) -> int:
    """Venting retrofit cost per kilowatt of enclosure volume, in cents."""
    validation.require_non_negative("runaway_total_cents", runaway_total_cents)
    validation.require_positive("runaway_capacity_watts", runaway_capacity_watts)
    return validation.ceil_div(runaway_total_cents * 1000, runaway_capacity_watts)


def thermal_runaway_area_capacity_watts(runaway_area_m2: int, runaway_watts_per_m2: int) -> int:
    """Watts the enclosure volume carries at a stated density."""
    validation.require_non_negative_fields(
        runaway_area_m2=runaway_area_m2,
        runaway_watts_per_m2=runaway_watts_per_m2,
    )
    return runaway_area_m2 * runaway_watts_per_m2


def thermal_runaway_share_loss_bp(
    runaway_affected_units: int, runaway_total_units: int, runaway_severity_bp: int
) -> int | None:
    """Yield loss when part of the battery enclosure fleet is affected."""
    validation.require_non_negative_fields(
        runaway_affected_units=runaway_affected_units,
        runaway_total_units=runaway_total_units,
    )
    validation.require_bp("runaway_severity_bp", runaway_severity_bp)
    if runaway_affected_units > runaway_total_units:
        raise errors.InputError("bad_value", "runaway_affected_units exceeds runaway_total_units")
    if runaway_total_units == 0:
        return None
    return runaway_affected_units * runaway_severity_bp // runaway_total_units


def thermal_runaway_gross_required_watts(runaway_net_watts: int, runaway_loss_bp: int) -> int:
    """Gross watts the battery enclosure must produce for a net target."""
    validation.require_non_negative("runaway_net_watts", runaway_net_watts)
    validation.require_bp("runaway_loss_bp", runaway_loss_bp)
    if runaway_loss_bp >= validation.FULL_BP:
        raise errors.InputError("bad_value", "runaway_loss_bp leaves no net output")
    return validation.ceil_div(
        runaway_net_watts * validation.FULL_BP, validation.FULL_BP - runaway_loss_bp
    )


def thermal_runaway_payback_months(
    runaway_cost_cents: int, runaway_monthly_saving_cents: int
) -> int:
    """Months for venting retrofit savings to repay the battery enclosure outlay."""
    validation.require_non_negative("runaway_cost_cents", runaway_cost_cents)
    validation.require_positive("runaway_monthly_saving_cents", runaway_monthly_saving_cents)
    return validation.ceil_div(runaway_cost_cents, runaway_monthly_saving_cents)
