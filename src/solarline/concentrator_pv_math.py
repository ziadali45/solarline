"""Concentrator PV arithmetic for solar PV operations.

Money is integer cents, ratios are integer basis points
(10000 bp = 100%), power is integer watts and energy is
integer watt-hours.  Figures describe the receiver;
signed margins stay signed and unknown shares are None.
"""

from solarline import errors, validation

__all__ = [
    "concentrator_pv_area_capacity_watts",
    "concentrator_pv_cost_per_kw_cents",
    "concentrator_pv_days_to_threshold",
    "concentrator_pv_energy_after_loss_wh",
    "concentrator_pv_gross_required_watts",
    "concentrator_pv_headroom_watts",
    "concentrator_pv_interval_days",
    "concentrator_pv_loss_wh",
    "concentrator_pv_payback_months",
    "concentrator_pv_share_loss_bp",
    "concentrator_pv_units_required",
    "concentrator_pv_utilisation_bp",
]


def concentrator_pv_headroom_watts(
    cpv_capacity_watts: int, cpv_committed_watts: int, cpv_reserve_watts: int
) -> int:
    """Spare aperture area after commitments and reserve for the receiver."""
    validation.require_non_negative_fields(
        cpv_capacity_watts=cpv_capacity_watts,
        cpv_committed_watts=cpv_committed_watts,
        cpv_reserve_watts=cpv_reserve_watts,
    )
    return cpv_capacity_watts - cpv_committed_watts - cpv_reserve_watts


def concentrator_pv_utilisation_bp(cpv_used_watts: int, cpv_capacity_watts: int) -> int | None:
    """Share of aperture area in use by the receiver, in basis points."""
    validation.require_non_negative_fields(
        cpv_used_watts=cpv_used_watts,
        cpv_capacity_watts=cpv_capacity_watts,
    )
    return validation.ratio_bp(
        "cpv_used_watts", cpv_used_watts, "cpv_capacity_watts", cpv_capacity_watts
    )


def concentrator_pv_units_required(cpv_target_watts: int, cpv_unit_watts: int) -> int:
    """Whole units of receiver needed to reach a watt target."""
    validation.require_non_negative("cpv_target_watts", cpv_target_watts)
    validation.require_positive("cpv_unit_watts", cpv_unit_watts)
    return validation.ceil_div(cpv_target_watts, cpv_unit_watts)


def concentrator_pv_energy_after_loss_wh(cpv_gross_wh: int, cpv_loss_bp: int) -> int:
    """Net watt-hours from the receiver after a stated loss share."""
    validation.require_non_negative("cpv_gross_wh", cpv_gross_wh)
    validation.require_bp("cpv_loss_bp", cpv_loss_bp)
    return cpv_gross_wh * (validation.FULL_BP - cpv_loss_bp) // validation.FULL_BP


def concentrator_pv_loss_wh(cpv_gross_wh: int, cpv_loss_bp: int) -> int:
    """Watt-hours lost by the receiver at a stated loss share."""
    validation.require_non_negative("cpv_gross_wh", cpv_gross_wh)
    validation.require_bp("cpv_loss_bp", cpv_loss_bp)
    return cpv_gross_wh * cpv_loss_bp // validation.FULL_BP


def concentrator_pv_days_to_threshold(
    cpv_current_units: int, cpv_threshold_units: int, cpv_units_per_day: int
) -> int:
    """Days until the receiver reaches a stated threshold."""
    validation.require_non_negative("cpv_current_units", cpv_current_units)
    validation.require_positive_fields(
        cpv_threshold_units=cpv_threshold_units,
        cpv_units_per_day=cpv_units_per_day,
    )
    if cpv_current_units >= cpv_threshold_units:
        return 0
    return validation.ceil_div(cpv_threshold_units - cpv_current_units, cpv_units_per_day)


def concentrator_pv_interval_days(cpv_units_per_day: int, cpv_allowable_units: int) -> int:
    """Whole days the receiver stays inside an allowance."""
    validation.require_positive("cpv_units_per_day", cpv_units_per_day)
    validation.require_non_negative("cpv_allowable_units", cpv_allowable_units)
    return cpv_allowable_units // cpv_units_per_day


def concentrator_pv_cost_per_kw_cents(cpv_total_cents: int, cpv_capacity_watts: int) -> int:
    """Optics alignment cost per kilowatt of aperture area, in cents."""
    validation.require_non_negative("cpv_total_cents", cpv_total_cents)
    validation.require_positive("cpv_capacity_watts", cpv_capacity_watts)
    return validation.ceil_div(cpv_total_cents * 1000, cpv_capacity_watts)


def concentrator_pv_area_capacity_watts(cpv_area_m2: int, cpv_watts_per_m2: int) -> int:
    """Watts the aperture area carries at a stated density."""
    validation.require_non_negative_fields(
        cpv_area_m2=cpv_area_m2,
        cpv_watts_per_m2=cpv_watts_per_m2,
    )
    return cpv_area_m2 * cpv_watts_per_m2


def concentrator_pv_share_loss_bp(
    cpv_affected_units: int, cpv_total_units: int, cpv_severity_bp: int
) -> int | None:
    """Yield loss when part of the receiver fleet is affected."""
    validation.require_non_negative_fields(
        cpv_affected_units=cpv_affected_units,
        cpv_total_units=cpv_total_units,
    )
    validation.require_bp("cpv_severity_bp", cpv_severity_bp)
    if cpv_affected_units > cpv_total_units:
        raise errors.InputError("bad_value", "cpv_affected_units exceeds cpv_total_units")
    if cpv_total_units == 0:
        return None
    return cpv_affected_units * cpv_severity_bp // cpv_total_units


def concentrator_pv_gross_required_watts(cpv_net_watts: int, cpv_loss_bp: int) -> int:
    """Gross watts the receiver must produce for a net target."""
    validation.require_non_negative("cpv_net_watts", cpv_net_watts)
    validation.require_bp("cpv_loss_bp", cpv_loss_bp)
    if cpv_loss_bp >= validation.FULL_BP:
        raise errors.InputError("bad_value", "cpv_loss_bp leaves no net output")
    return validation.ceil_div(cpv_net_watts * validation.FULL_BP, validation.FULL_BP - cpv_loss_bp)


def concentrator_pv_payback_months(cpv_cost_cents: int, cpv_monthly_saving_cents: int) -> int:
    """Months for optics alignment savings to repay the receiver outlay."""
    validation.require_non_negative("cpv_cost_cents", cpv_cost_cents)
    validation.require_positive("cpv_monthly_saving_cents", cpv_monthly_saving_cents)
    return validation.ceil_div(cpv_cost_cents, cpv_monthly_saving_cents)
