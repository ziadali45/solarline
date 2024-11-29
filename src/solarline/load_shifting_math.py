"""Load shifting arithmetic for solar PV operations.

Money is integer cents, ratios are integer basis points
(10000 bp = 100%), power is integer watts and energy is
integer watt-hours.  Figures describe the flexible load;
signed margins stay signed and unknown shares are None.
"""

from solarline import errors, validation

__all__ = [
    "load_shifting_area_capacity_watts",
    "load_shifting_cost_per_kw_cents",
    "load_shifting_days_to_threshold",
    "load_shifting_energy_after_loss_wh",
    "load_shifting_gross_required_watts",
    "load_shifting_headroom_watts",
    "load_shifting_interval_days",
    "load_shifting_loss_wh",
    "load_shifting_payback_months",
    "load_shifting_share_loss_bp",
    "load_shifting_units_required",
    "load_shifting_utilisation_bp",
]


def load_shifting_headroom_watts(
    shift_capacity_watts: int, shift_committed_watts: int, shift_reserve_watts: int
) -> int:
    """Spare shift window after commitments and reserve for the flexible load."""
    validation.require_non_negative_fields(
        shift_capacity_watts=shift_capacity_watts,
        shift_committed_watts=shift_committed_watts,
        shift_reserve_watts=shift_reserve_watts,
    )
    return shift_capacity_watts - shift_committed_watts - shift_reserve_watts


def load_shifting_utilisation_bp(shift_used_watts: int, shift_capacity_watts: int) -> int | None:
    """Share of shift window in use by the flexible load, in basis points."""
    validation.require_non_negative_fields(
        shift_used_watts=shift_used_watts,
        shift_capacity_watts=shift_capacity_watts,
    )
    return validation.ratio_bp(
        "shift_used_watts", shift_used_watts, "shift_capacity_watts", shift_capacity_watts
    )


def load_shifting_units_required(shift_target_watts: int, shift_unit_watts: int) -> int:
    """Whole units of flexible load needed to reach a watt target."""
    validation.require_non_negative("shift_target_watts", shift_target_watts)
    validation.require_positive("shift_unit_watts", shift_unit_watts)
    return validation.ceil_div(shift_target_watts, shift_unit_watts)


def load_shifting_energy_after_loss_wh(shift_gross_wh: int, shift_loss_bp: int) -> int:
    """Net watt-hours from the flexible load after a stated loss share."""
    validation.require_non_negative("shift_gross_wh", shift_gross_wh)
    validation.require_bp("shift_loss_bp", shift_loss_bp)
    return shift_gross_wh * (validation.FULL_BP - shift_loss_bp) // validation.FULL_BP


def load_shifting_loss_wh(shift_gross_wh: int, shift_loss_bp: int) -> int:
    """Watt-hours lost by the flexible load at a stated loss share."""
    validation.require_non_negative("shift_gross_wh", shift_gross_wh)
    validation.require_bp("shift_loss_bp", shift_loss_bp)
    return shift_gross_wh * shift_loss_bp // validation.FULL_BP


def load_shifting_days_to_threshold(
    shift_current_units: int, shift_threshold_units: int, shift_units_per_day: int
) -> int:
    """Days until the flexible load reaches a stated threshold."""
    validation.require_non_negative("shift_current_units", shift_current_units)
    validation.require_positive_fields(
        shift_threshold_units=shift_threshold_units,
        shift_units_per_day=shift_units_per_day,
    )
    if shift_current_units >= shift_threshold_units:
        return 0
    return validation.ceil_div(shift_threshold_units - shift_current_units, shift_units_per_day)


def load_shifting_interval_days(shift_units_per_day: int, shift_allowable_units: int) -> int:
    """Whole days the flexible load stays inside an allowance."""
    validation.require_positive("shift_units_per_day", shift_units_per_day)
    validation.require_non_negative("shift_allowable_units", shift_allowable_units)
    return shift_allowable_units // shift_units_per_day


def load_shifting_cost_per_kw_cents(shift_total_cents: int, shift_capacity_watts: int) -> int:
    """Incentive payment cost per kilowatt of shift window, in cents."""
    validation.require_non_negative("shift_total_cents", shift_total_cents)
    validation.require_positive("shift_capacity_watts", shift_capacity_watts)
    return validation.ceil_div(shift_total_cents * 1000, shift_capacity_watts)


def load_shifting_area_capacity_watts(shift_area_m2: int, shift_watts_per_m2: int) -> int:
    """Watts the shift window carries at a stated density."""
    validation.require_non_negative_fields(
        shift_area_m2=shift_area_m2,
        shift_watts_per_m2=shift_watts_per_m2,
    )
    return shift_area_m2 * shift_watts_per_m2


def load_shifting_share_loss_bp(
    shift_affected_units: int, shift_total_units: int, shift_severity_bp: int
) -> int | None:
    """Yield loss when part of the flexible load fleet is affected."""
    validation.require_non_negative_fields(
        shift_affected_units=shift_affected_units,
        shift_total_units=shift_total_units,
    )
    validation.require_bp("shift_severity_bp", shift_severity_bp)
    if shift_affected_units > shift_total_units:
        raise errors.InputError("bad_value", "shift_affected_units exceeds shift_total_units")
    if shift_total_units == 0:
        return None
    return shift_affected_units * shift_severity_bp // shift_total_units


def load_shifting_gross_required_watts(shift_net_watts: int, shift_loss_bp: int) -> int:
    """Gross watts the flexible load must produce for a net target."""
    validation.require_non_negative("shift_net_watts", shift_net_watts)
    validation.require_bp("shift_loss_bp", shift_loss_bp)
    if shift_loss_bp >= validation.FULL_BP:
        raise errors.InputError("bad_value", "shift_loss_bp leaves no net output")
    return validation.ceil_div(
        shift_net_watts * validation.FULL_BP, validation.FULL_BP - shift_loss_bp
    )


def load_shifting_payback_months(shift_cost_cents: int, shift_monthly_saving_cents: int) -> int:
    """Months for incentive payment savings to repay the flexible load outlay."""
    validation.require_non_negative("shift_cost_cents", shift_cost_cents)
    validation.require_positive("shift_monthly_saving_cents", shift_monthly_saving_cents)
    return validation.ceil_div(shift_cost_cents, shift_monthly_saving_cents)
