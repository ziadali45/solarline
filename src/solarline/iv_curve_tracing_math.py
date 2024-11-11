"""IV curve tracing arithmetic for solar PV operations.

Money is integer cents, ratios are integer basis points
(10000 bp = 100%), power is integer watts and energy is
integer watt-hours.  Figures describe the traced string;
signed margins stay signed and unknown shares are None.
"""

from solarline import errors, validation

__all__ = [
    "iv_curve_tracing_area_capacity_watts",
    "iv_curve_tracing_cost_per_kw_cents",
    "iv_curve_tracing_days_to_threshold",
    "iv_curve_tracing_energy_after_loss_wh",
    "iv_curve_tracing_gross_required_watts",
    "iv_curve_tracing_headroom_watts",
    "iv_curve_tracing_interval_days",
    "iv_curve_tracing_loss_wh",
    "iv_curve_tracing_payback_months",
    "iv_curve_tracing_share_loss_bp",
    "iv_curve_tracing_units_required",
    "iv_curve_tracing_utilisation_bp",
]


def iv_curve_tracing_headroom_watts(
    ivcurve_capacity_watts: int, ivcurve_committed_watts: int, ivcurve_reserve_watts: int
) -> int:
    """Spare string capacity after commitments and reserve for the traced string."""
    validation.require_non_negative_fields(
        ivcurve_capacity_watts=ivcurve_capacity_watts,
        ivcurve_committed_watts=ivcurve_committed_watts,
        ivcurve_reserve_watts=ivcurve_reserve_watts,
    )
    return ivcurve_capacity_watts - ivcurve_committed_watts - ivcurve_reserve_watts


def iv_curve_tracing_utilisation_bp(
    ivcurve_used_watts: int, ivcurve_capacity_watts: int
) -> int | None:
    """Share of string capacity in use by the traced string, in basis points."""
    validation.require_non_negative_fields(
        ivcurve_used_watts=ivcurve_used_watts,
        ivcurve_capacity_watts=ivcurve_capacity_watts,
    )
    return validation.ratio_bp(
        "ivcurve_used_watts", ivcurve_used_watts, "ivcurve_capacity_watts", ivcurve_capacity_watts
    )


def iv_curve_tracing_units_required(ivcurve_target_watts: int, ivcurve_unit_watts: int) -> int:
    """Whole units of traced string needed to reach a watt target."""
    validation.require_non_negative("ivcurve_target_watts", ivcurve_target_watts)
    validation.require_positive("ivcurve_unit_watts", ivcurve_unit_watts)
    return validation.ceil_div(ivcurve_target_watts, ivcurve_unit_watts)


def iv_curve_tracing_energy_after_loss_wh(ivcurve_gross_wh: int, ivcurve_loss_bp: int) -> int:
    """Net watt-hours from the traced string after a stated loss share."""
    validation.require_non_negative("ivcurve_gross_wh", ivcurve_gross_wh)
    validation.require_bp("ivcurve_loss_bp", ivcurve_loss_bp)
    return ivcurve_gross_wh * (validation.FULL_BP - ivcurve_loss_bp) // validation.FULL_BP


def iv_curve_tracing_loss_wh(ivcurve_gross_wh: int, ivcurve_loss_bp: int) -> int:
    """Watt-hours lost by the traced string at a stated loss share."""
    validation.require_non_negative("ivcurve_gross_wh", ivcurve_gross_wh)
    validation.require_bp("ivcurve_loss_bp", ivcurve_loss_bp)
    return ivcurve_gross_wh * ivcurve_loss_bp // validation.FULL_BP


def iv_curve_tracing_days_to_threshold(
    ivcurve_current_units: int, ivcurve_threshold_units: int, ivcurve_units_per_day: int
) -> int:
    """Days until the traced string reaches a stated threshold."""
    validation.require_non_negative("ivcurve_current_units", ivcurve_current_units)
    validation.require_positive_fields(
        ivcurve_threshold_units=ivcurve_threshold_units,
        ivcurve_units_per_day=ivcurve_units_per_day,
    )
    if ivcurve_current_units >= ivcurve_threshold_units:
        return 0
    return validation.ceil_div(
        ivcurve_threshold_units - ivcurve_current_units, ivcurve_units_per_day
    )


def iv_curve_tracing_interval_days(ivcurve_units_per_day: int, ivcurve_allowable_units: int) -> int:
    """Whole days the traced string stays inside an allowance."""
    validation.require_positive("ivcurve_units_per_day", ivcurve_units_per_day)
    validation.require_non_negative("ivcurve_allowable_units", ivcurve_allowable_units)
    return ivcurve_allowable_units // ivcurve_units_per_day


def iv_curve_tracing_cost_per_kw_cents(
    ivcurve_total_cents: int, ivcurve_capacity_watts: int
) -> int:
    """Tracer hire cost per kilowatt of string capacity, in cents."""
    validation.require_non_negative("ivcurve_total_cents", ivcurve_total_cents)
    validation.require_positive("ivcurve_capacity_watts", ivcurve_capacity_watts)
    return validation.ceil_div(ivcurve_total_cents * 1000, ivcurve_capacity_watts)


def iv_curve_tracing_area_capacity_watts(ivcurve_area_m2: int, ivcurve_watts_per_m2: int) -> int:
    """Watts the string capacity carries at a stated density."""
    validation.require_non_negative_fields(
        ivcurve_area_m2=ivcurve_area_m2,
        ivcurve_watts_per_m2=ivcurve_watts_per_m2,
    )
    return ivcurve_area_m2 * ivcurve_watts_per_m2


def iv_curve_tracing_share_loss_bp(
    ivcurve_affected_units: int, ivcurve_total_units: int, ivcurve_severity_bp: int
) -> int | None:
    """Yield loss when part of the traced string fleet is affected."""
    validation.require_non_negative_fields(
        ivcurve_affected_units=ivcurve_affected_units,
        ivcurve_total_units=ivcurve_total_units,
    )
    validation.require_bp("ivcurve_severity_bp", ivcurve_severity_bp)
    if ivcurve_affected_units > ivcurve_total_units:
        raise errors.InputError("bad_value", "ivcurve_affected_units exceeds ivcurve_total_units")
    if ivcurve_total_units == 0:
        return None
    return ivcurve_affected_units * ivcurve_severity_bp // ivcurve_total_units


def iv_curve_tracing_gross_required_watts(ivcurve_net_watts: int, ivcurve_loss_bp: int) -> int:
    """Gross watts the traced string must produce for a net target."""
    validation.require_non_negative("ivcurve_net_watts", ivcurve_net_watts)
    validation.require_bp("ivcurve_loss_bp", ivcurve_loss_bp)
    if ivcurve_loss_bp >= validation.FULL_BP:
        raise errors.InputError("bad_value", "ivcurve_loss_bp leaves no net output")
    return validation.ceil_div(
        ivcurve_net_watts * validation.FULL_BP, validation.FULL_BP - ivcurve_loss_bp
    )


def iv_curve_tracing_payback_months(
    ivcurve_cost_cents: int, ivcurve_monthly_saving_cents: int
) -> int:
    """Months for tracer hire savings to repay the traced string outlay."""
    validation.require_non_negative("ivcurve_cost_cents", ivcurve_cost_cents)
    validation.require_positive("ivcurve_monthly_saving_cents", ivcurve_monthly_saving_cents)
    return validation.ceil_div(ivcurve_cost_cents, ivcurve_monthly_saving_cents)
