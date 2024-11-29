"""Peak shaving arithmetic for solar PV operations.

Money is integer cents, ratios are integer basis points
(10000 bp = 100%), power is integer watts and energy is
integer watt-hours.  Figures describe the peak event;
signed margins stay signed and unknown shares are None.
"""

from solarline import errors, validation

__all__ = [
    "peak_shaving_area_capacity_watts",
    "peak_shaving_cost_per_kw_cents",
    "peak_shaving_days_to_threshold",
    "peak_shaving_energy_after_loss_wh",
    "peak_shaving_gross_required_watts",
    "peak_shaving_headroom_watts",
    "peak_shaving_interval_days",
    "peak_shaving_loss_wh",
    "peak_shaving_payback_months",
    "peak_shaving_share_loss_bp",
    "peak_shaving_units_required",
    "peak_shaving_utilisation_bp",
]


def peak_shaving_headroom_watts(
    peak_capacity_watts: int, peak_committed_watts: int, peak_reserve_watts: int
) -> int:
    """Spare shaved capacity after commitments and reserve for the peak event."""
    validation.require_non_negative_fields(
        peak_capacity_watts=peak_capacity_watts,
        peak_committed_watts=peak_committed_watts,
        peak_reserve_watts=peak_reserve_watts,
    )
    return peak_capacity_watts - peak_committed_watts - peak_reserve_watts


def peak_shaving_utilisation_bp(peak_used_watts: int, peak_capacity_watts: int) -> int | None:
    """Share of shaved capacity in use by the peak event, in basis points."""
    validation.require_non_negative_fields(
        peak_used_watts=peak_used_watts,
        peak_capacity_watts=peak_capacity_watts,
    )
    return validation.ratio_bp(
        "peak_used_watts", peak_used_watts, "peak_capacity_watts", peak_capacity_watts
    )


def peak_shaving_units_required(peak_target_watts: int, peak_unit_watts: int) -> int:
    """Whole units of peak event needed to reach a watt target."""
    validation.require_non_negative("peak_target_watts", peak_target_watts)
    validation.require_positive("peak_unit_watts", peak_unit_watts)
    return validation.ceil_div(peak_target_watts, peak_unit_watts)


def peak_shaving_energy_after_loss_wh(peak_gross_wh: int, peak_loss_bp: int) -> int:
    """Net watt-hours from the peak event after a stated loss share."""
    validation.require_non_negative("peak_gross_wh", peak_gross_wh)
    validation.require_bp("peak_loss_bp", peak_loss_bp)
    return peak_gross_wh * (validation.FULL_BP - peak_loss_bp) // validation.FULL_BP


def peak_shaving_loss_wh(peak_gross_wh: int, peak_loss_bp: int) -> int:
    """Watt-hours lost by the peak event at a stated loss share."""
    validation.require_non_negative("peak_gross_wh", peak_gross_wh)
    validation.require_bp("peak_loss_bp", peak_loss_bp)
    return peak_gross_wh * peak_loss_bp // validation.FULL_BP


def peak_shaving_days_to_threshold(
    peak_current_units: int, peak_threshold_units: int, peak_units_per_day: int
) -> int:
    """Days until the peak event reaches a stated threshold."""
    validation.require_non_negative("peak_current_units", peak_current_units)
    validation.require_positive_fields(
        peak_threshold_units=peak_threshold_units,
        peak_units_per_day=peak_units_per_day,
    )
    if peak_current_units >= peak_threshold_units:
        return 0
    return validation.ceil_div(peak_threshold_units - peak_current_units, peak_units_per_day)


def peak_shaving_interval_days(peak_units_per_day: int, peak_allowable_units: int) -> int:
    """Whole days the peak event stays inside an allowance."""
    validation.require_positive("peak_units_per_day", peak_units_per_day)
    validation.require_non_negative("peak_allowable_units", peak_allowable_units)
    return peak_allowable_units // peak_units_per_day


def peak_shaving_cost_per_kw_cents(peak_total_cents: int, peak_capacity_watts: int) -> int:
    """Demand charge cost per kilowatt of shaved capacity, in cents."""
    validation.require_non_negative("peak_total_cents", peak_total_cents)
    validation.require_positive("peak_capacity_watts", peak_capacity_watts)
    return validation.ceil_div(peak_total_cents * 1000, peak_capacity_watts)


def peak_shaving_area_capacity_watts(peak_area_m2: int, peak_watts_per_m2: int) -> int:
    """Watts the shaved capacity carries at a stated density."""
    validation.require_non_negative_fields(
        peak_area_m2=peak_area_m2,
        peak_watts_per_m2=peak_watts_per_m2,
    )
    return peak_area_m2 * peak_watts_per_m2


def peak_shaving_share_loss_bp(
    peak_affected_units: int, peak_total_units: int, peak_severity_bp: int
) -> int | None:
    """Yield loss when part of the peak event fleet is affected."""
    validation.require_non_negative_fields(
        peak_affected_units=peak_affected_units,
        peak_total_units=peak_total_units,
    )
    validation.require_bp("peak_severity_bp", peak_severity_bp)
    if peak_affected_units > peak_total_units:
        raise errors.InputError("bad_value", "peak_affected_units exceeds peak_total_units")
    if peak_total_units == 0:
        return None
    return peak_affected_units * peak_severity_bp // peak_total_units


def peak_shaving_gross_required_watts(peak_net_watts: int, peak_loss_bp: int) -> int:
    """Gross watts the peak event must produce for a net target."""
    validation.require_non_negative("peak_net_watts", peak_net_watts)
    validation.require_bp("peak_loss_bp", peak_loss_bp)
    if peak_loss_bp >= validation.FULL_BP:
        raise errors.InputError("bad_value", "peak_loss_bp leaves no net output")
    return validation.ceil_div(
        peak_net_watts * validation.FULL_BP, validation.FULL_BP - peak_loss_bp
    )


def peak_shaving_payback_months(peak_cost_cents: int, peak_monthly_saving_cents: int) -> int:
    """Months for demand charge savings to repay the peak event outlay."""
    validation.require_non_negative("peak_cost_cents", peak_cost_cents)
    validation.require_positive("peak_monthly_saving_cents", peak_monthly_saving_cents)
    return validation.ceil_div(peak_cost_cents, peak_monthly_saving_cents)
