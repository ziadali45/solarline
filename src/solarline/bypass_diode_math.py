"""Bypass diode arithmetic for solar PV operations.

Money is integer cents, ratios are integer basis points
(10000 bp = 100%), power is integer watts and energy is
integer watt-hours.  Figures describe the diode group;
signed margins stay signed and unknown shares are None.
"""

from solarline import errors, validation

__all__ = [
    "bypass_diode_area_capacity_watts",
    "bypass_diode_cost_per_kw_cents",
    "bypass_diode_days_to_threshold",
    "bypass_diode_energy_after_loss_wh",
    "bypass_diode_gross_required_watts",
    "bypass_diode_headroom_watts",
    "bypass_diode_interval_days",
    "bypass_diode_loss_wh",
    "bypass_diode_payback_months",
    "bypass_diode_share_loss_bp",
    "bypass_diode_units_required",
    "bypass_diode_utilisation_bp",
]


def bypass_diode_headroom_watts(
    diode_capacity_watts: int, diode_committed_watts: int, diode_reserve_watts: int
) -> int:
    """Spare protected cells after commitments and reserve for the diode group."""
    validation.require_non_negative_fields(
        diode_capacity_watts=diode_capacity_watts,
        diode_committed_watts=diode_committed_watts,
        diode_reserve_watts=diode_reserve_watts,
    )
    return diode_capacity_watts - diode_committed_watts - diode_reserve_watts


def bypass_diode_utilisation_bp(diode_used_watts: int, diode_capacity_watts: int) -> int | None:
    """Share of protected cells in use by the diode group, in basis points."""
    validation.require_non_negative_fields(
        diode_used_watts=diode_used_watts,
        diode_capacity_watts=diode_capacity_watts,
    )
    return validation.ratio_bp(
        "diode_used_watts", diode_used_watts, "diode_capacity_watts", diode_capacity_watts
    )


def bypass_diode_units_required(diode_target_watts: int, diode_unit_watts: int) -> int:
    """Whole units of diode group needed to reach a watt target."""
    validation.require_non_negative("diode_target_watts", diode_target_watts)
    validation.require_positive("diode_unit_watts", diode_unit_watts)
    return validation.ceil_div(diode_target_watts, diode_unit_watts)


def bypass_diode_energy_after_loss_wh(diode_gross_wh: int, diode_loss_bp: int) -> int:
    """Net watt-hours from the diode group after a stated loss share."""
    validation.require_non_negative("diode_gross_wh", diode_gross_wh)
    validation.require_bp("diode_loss_bp", diode_loss_bp)
    return diode_gross_wh * (validation.FULL_BP - diode_loss_bp) // validation.FULL_BP


def bypass_diode_loss_wh(diode_gross_wh: int, diode_loss_bp: int) -> int:
    """Watt-hours lost by the diode group at a stated loss share."""
    validation.require_non_negative("diode_gross_wh", diode_gross_wh)
    validation.require_bp("diode_loss_bp", diode_loss_bp)
    return diode_gross_wh * diode_loss_bp // validation.FULL_BP


def bypass_diode_days_to_threshold(
    diode_current_units: int, diode_threshold_units: int, diode_units_per_day: int
) -> int:
    """Days until the diode group reaches a stated threshold."""
    validation.require_non_negative("diode_current_units", diode_current_units)
    validation.require_positive_fields(
        diode_threshold_units=diode_threshold_units,
        diode_units_per_day=diode_units_per_day,
    )
    if diode_current_units >= diode_threshold_units:
        return 0
    return validation.ceil_div(diode_threshold_units - diode_current_units, diode_units_per_day)


def bypass_diode_interval_days(diode_units_per_day: int, diode_allowable_units: int) -> int:
    """Whole days the diode group stays inside an allowance."""
    validation.require_positive("diode_units_per_day", diode_units_per_day)
    validation.require_non_negative("diode_allowable_units", diode_allowable_units)
    return diode_allowable_units // diode_units_per_day


def bypass_diode_cost_per_kw_cents(diode_total_cents: int, diode_capacity_watts: int) -> int:
    """Diode replacement cost per kilowatt of protected cells, in cents."""
    validation.require_non_negative("diode_total_cents", diode_total_cents)
    validation.require_positive("diode_capacity_watts", diode_capacity_watts)
    return validation.ceil_div(diode_total_cents * 1000, diode_capacity_watts)


def bypass_diode_area_capacity_watts(diode_area_m2: int, diode_watts_per_m2: int) -> int:
    """Watts the protected cells carries at a stated density."""
    validation.require_non_negative_fields(
        diode_area_m2=diode_area_m2,
        diode_watts_per_m2=diode_watts_per_m2,
    )
    return diode_area_m2 * diode_watts_per_m2


def bypass_diode_share_loss_bp(
    diode_affected_units: int, diode_total_units: int, diode_severity_bp: int
) -> int | None:
    """Yield loss when part of the diode group fleet is affected."""
    validation.require_non_negative_fields(
        diode_affected_units=diode_affected_units,
        diode_total_units=diode_total_units,
    )
    validation.require_bp("diode_severity_bp", diode_severity_bp)
    if diode_affected_units > diode_total_units:
        raise errors.InputError("bad_value", "diode_affected_units exceeds diode_total_units")
    if diode_total_units == 0:
        return None
    return diode_affected_units * diode_severity_bp // diode_total_units


def bypass_diode_gross_required_watts(diode_net_watts: int, diode_loss_bp: int) -> int:
    """Gross watts the diode group must produce for a net target."""
    validation.require_non_negative("diode_net_watts", diode_net_watts)
    validation.require_bp("diode_loss_bp", diode_loss_bp)
    if diode_loss_bp >= validation.FULL_BP:
        raise errors.InputError("bad_value", "diode_loss_bp leaves no net output")
    return validation.ceil_div(
        diode_net_watts * validation.FULL_BP, validation.FULL_BP - diode_loss_bp
    )


def bypass_diode_payback_months(diode_cost_cents: int, diode_monthly_saving_cents: int) -> int:
    """Months for diode replacement savings to repay the diode group outlay."""
    validation.require_non_negative("diode_cost_cents", diode_cost_cents)
    validation.require_positive("diode_monthly_saving_cents", diode_monthly_saving_cents)
    return validation.ceil_div(diode_cost_cents, diode_monthly_saving_cents)
