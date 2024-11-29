"""Arc fault protection arithmetic for solar PV operations.

Money is integer cents, ratios are integer basis points
(10000 bp = 100%), power is integer watts and energy is
integer watt-hours.  Figures describe the protected circuit;
signed margins stay signed and unknown shares are None.
"""

from solarline import errors, validation

__all__ = [
    "arc_fault_area_capacity_watts",
    "arc_fault_cost_per_kw_cents",
    "arc_fault_days_to_threshold",
    "arc_fault_energy_after_loss_wh",
    "arc_fault_gross_required_watts",
    "arc_fault_headroom_watts",
    "arc_fault_interval_days",
    "arc_fault_loss_wh",
    "arc_fault_payback_months",
    "arc_fault_share_loss_bp",
    "arc_fault_units_required",
    "arc_fault_utilisation_bp",
]


def arc_fault_headroom_watts(
    arc_capacity_watts: int, arc_committed_watts: int, arc_reserve_watts: int
) -> int:
    """Spare circuit capacity after commitments and reserve for the protected circuit."""
    validation.require_non_negative_fields(
        arc_capacity_watts=arc_capacity_watts,
        arc_committed_watts=arc_committed_watts,
        arc_reserve_watts=arc_reserve_watts,
    )
    return arc_capacity_watts - arc_committed_watts - arc_reserve_watts


def arc_fault_utilisation_bp(arc_used_watts: int, arc_capacity_watts: int) -> int | None:
    """Share of circuit capacity in use by the protected circuit, in basis points."""
    validation.require_non_negative_fields(
        arc_used_watts=arc_used_watts,
        arc_capacity_watts=arc_capacity_watts,
    )
    return validation.ratio_bp(
        "arc_used_watts", arc_used_watts, "arc_capacity_watts", arc_capacity_watts
    )


def arc_fault_units_required(arc_target_watts: int, arc_unit_watts: int) -> int:
    """Whole units of protected circuit needed to reach a watt target."""
    validation.require_non_negative("arc_target_watts", arc_target_watts)
    validation.require_positive("arc_unit_watts", arc_unit_watts)
    return validation.ceil_div(arc_target_watts, arc_unit_watts)


def arc_fault_energy_after_loss_wh(arc_gross_wh: int, arc_loss_bp: int) -> int:
    """Net watt-hours from the protected circuit after a stated loss share."""
    validation.require_non_negative("arc_gross_wh", arc_gross_wh)
    validation.require_bp("arc_loss_bp", arc_loss_bp)
    return arc_gross_wh * (validation.FULL_BP - arc_loss_bp) // validation.FULL_BP


def arc_fault_loss_wh(arc_gross_wh: int, arc_loss_bp: int) -> int:
    """Watt-hours lost by the protected circuit at a stated loss share."""
    validation.require_non_negative("arc_gross_wh", arc_gross_wh)
    validation.require_bp("arc_loss_bp", arc_loss_bp)
    return arc_gross_wh * arc_loss_bp // validation.FULL_BP


def arc_fault_days_to_threshold(
    arc_current_units: int, arc_threshold_units: int, arc_units_per_day: int
) -> int:
    """Days until the protected circuit reaches a stated threshold."""
    validation.require_non_negative("arc_current_units", arc_current_units)
    validation.require_positive_fields(
        arc_threshold_units=arc_threshold_units,
        arc_units_per_day=arc_units_per_day,
    )
    if arc_current_units >= arc_threshold_units:
        return 0
    return validation.ceil_div(arc_threshold_units - arc_current_units, arc_units_per_day)


def arc_fault_interval_days(arc_units_per_day: int, arc_allowable_units: int) -> int:
    """Whole days the protected circuit stays inside an allowance."""
    validation.require_positive("arc_units_per_day", arc_units_per_day)
    validation.require_non_negative("arc_allowable_units", arc_allowable_units)
    return arc_allowable_units // arc_units_per_day


def arc_fault_cost_per_kw_cents(arc_total_cents: int, arc_capacity_watts: int) -> int:
    """Detector testing cost per kilowatt of circuit capacity, in cents."""
    validation.require_non_negative("arc_total_cents", arc_total_cents)
    validation.require_positive("arc_capacity_watts", arc_capacity_watts)
    return validation.ceil_div(arc_total_cents * 1000, arc_capacity_watts)


def arc_fault_area_capacity_watts(arc_area_m2: int, arc_watts_per_m2: int) -> int:
    """Watts the circuit capacity carries at a stated density."""
    validation.require_non_negative_fields(
        arc_area_m2=arc_area_m2,
        arc_watts_per_m2=arc_watts_per_m2,
    )
    return arc_area_m2 * arc_watts_per_m2


def arc_fault_share_loss_bp(
    arc_affected_units: int, arc_total_units: int, arc_severity_bp: int
) -> int | None:
    """Yield loss when part of the protected circuit fleet is affected."""
    validation.require_non_negative_fields(
        arc_affected_units=arc_affected_units,
        arc_total_units=arc_total_units,
    )
    validation.require_bp("arc_severity_bp", arc_severity_bp)
    if arc_affected_units > arc_total_units:
        raise errors.InputError("bad_value", "arc_affected_units exceeds arc_total_units")
    if arc_total_units == 0:
        return None
    return arc_affected_units * arc_severity_bp // arc_total_units


def arc_fault_gross_required_watts(arc_net_watts: int, arc_loss_bp: int) -> int:
    """Gross watts the protected circuit must produce for a net target."""
    validation.require_non_negative("arc_net_watts", arc_net_watts)
    validation.require_bp("arc_loss_bp", arc_loss_bp)
    if arc_loss_bp >= validation.FULL_BP:
        raise errors.InputError("bad_value", "arc_loss_bp leaves no net output")
    return validation.ceil_div(arc_net_watts * validation.FULL_BP, validation.FULL_BP - arc_loss_bp)


def arc_fault_payback_months(arc_cost_cents: int, arc_monthly_saving_cents: int) -> int:
    """Months for detector testing savings to repay the protected circuit outlay."""
    validation.require_non_negative("arc_cost_cents", arc_cost_cents)
    validation.require_positive("arc_monthly_saving_cents", arc_monthly_saving_cents)
    return validation.ceil_div(arc_cost_cents, arc_monthly_saving_cents)
