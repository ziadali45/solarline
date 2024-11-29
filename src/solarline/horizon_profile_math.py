"""Horizon profile arithmetic for solar PV operations.

Money is integer cents, ratios are integer basis points
(10000 bp = 100%), power is integer watts and energy is
integer watt-hours.  Figures describe the shaded row;
signed margins stay signed and unknown shares are None.
"""

from solarline import errors, validation

__all__ = [
    "horizon_profile_area_capacity_watts",
    "horizon_profile_cost_per_kw_cents",
    "horizon_profile_days_to_threshold",
    "horizon_profile_energy_after_loss_wh",
    "horizon_profile_gross_required_watts",
    "horizon_profile_headroom_watts",
    "horizon_profile_interval_days",
    "horizon_profile_loss_wh",
    "horizon_profile_payback_months",
    "horizon_profile_share_loss_bp",
    "horizon_profile_units_required",
    "horizon_profile_utilisation_bp",
]


def horizon_profile_headroom_watts(
    horizon_capacity_watts: int, horizon_committed_watts: int, horizon_reserve_watts: int
) -> int:
    """Spare visible sky after commitments and reserve for the shaded row."""
    validation.require_non_negative_fields(
        horizon_capacity_watts=horizon_capacity_watts,
        horizon_committed_watts=horizon_committed_watts,
        horizon_reserve_watts=horizon_reserve_watts,
    )
    return horizon_capacity_watts - horizon_committed_watts - horizon_reserve_watts


def horizon_profile_utilisation_bp(
    horizon_used_watts: int, horizon_capacity_watts: int
) -> int | None:
    """Share of visible sky in use by the shaded row, in basis points."""
    validation.require_non_negative_fields(
        horizon_used_watts=horizon_used_watts,
        horizon_capacity_watts=horizon_capacity_watts,
    )
    return validation.ratio_bp(
        "horizon_used_watts", horizon_used_watts, "horizon_capacity_watts", horizon_capacity_watts
    )


def horizon_profile_units_required(horizon_target_watts: int, horizon_unit_watts: int) -> int:
    """Whole units of shaded row needed to reach a watt target."""
    validation.require_non_negative("horizon_target_watts", horizon_target_watts)
    validation.require_positive("horizon_unit_watts", horizon_unit_watts)
    return validation.ceil_div(horizon_target_watts, horizon_unit_watts)


def horizon_profile_energy_after_loss_wh(horizon_gross_wh: int, horizon_loss_bp: int) -> int:
    """Net watt-hours from the shaded row after a stated loss share."""
    validation.require_non_negative("horizon_gross_wh", horizon_gross_wh)
    validation.require_bp("horizon_loss_bp", horizon_loss_bp)
    return horizon_gross_wh * (validation.FULL_BP - horizon_loss_bp) // validation.FULL_BP


def horizon_profile_loss_wh(horizon_gross_wh: int, horizon_loss_bp: int) -> int:
    """Watt-hours lost by the shaded row at a stated loss share."""
    validation.require_non_negative("horizon_gross_wh", horizon_gross_wh)
    validation.require_bp("horizon_loss_bp", horizon_loss_bp)
    return horizon_gross_wh * horizon_loss_bp // validation.FULL_BP


def horizon_profile_days_to_threshold(
    horizon_current_units: int, horizon_threshold_units: int, horizon_units_per_day: int
) -> int:
    """Days until the shaded row reaches a stated threshold."""
    validation.require_non_negative("horizon_current_units", horizon_current_units)
    validation.require_positive_fields(
        horizon_threshold_units=horizon_threshold_units,
        horizon_units_per_day=horizon_units_per_day,
    )
    if horizon_current_units >= horizon_threshold_units:
        return 0
    return validation.ceil_div(
        horizon_threshold_units - horizon_current_units, horizon_units_per_day
    )


def horizon_profile_interval_days(horizon_units_per_day: int, horizon_allowable_units: int) -> int:
    """Whole days the shaded row stays inside an allowance."""
    validation.require_positive("horizon_units_per_day", horizon_units_per_day)
    validation.require_non_negative("horizon_allowable_units", horizon_allowable_units)
    return horizon_allowable_units // horizon_units_per_day


def horizon_profile_cost_per_kw_cents(horizon_total_cents: int, horizon_capacity_watts: int) -> int:
    """Survey update cost per kilowatt of visible sky, in cents."""
    validation.require_non_negative("horizon_total_cents", horizon_total_cents)
    validation.require_positive("horizon_capacity_watts", horizon_capacity_watts)
    return validation.ceil_div(horizon_total_cents * 1000, horizon_capacity_watts)


def horizon_profile_area_capacity_watts(horizon_area_m2: int, horizon_watts_per_m2: int) -> int:
    """Watts the visible sky carries at a stated density."""
    validation.require_non_negative_fields(
        horizon_area_m2=horizon_area_m2,
        horizon_watts_per_m2=horizon_watts_per_m2,
    )
    return horizon_area_m2 * horizon_watts_per_m2


def horizon_profile_share_loss_bp(
    horizon_affected_units: int, horizon_total_units: int, horizon_severity_bp: int
) -> int | None:
    """Yield loss when part of the shaded row fleet is affected."""
    validation.require_non_negative_fields(
        horizon_affected_units=horizon_affected_units,
        horizon_total_units=horizon_total_units,
    )
    validation.require_bp("horizon_severity_bp", horizon_severity_bp)
    if horizon_affected_units > horizon_total_units:
        raise errors.InputError("bad_value", "horizon_affected_units exceeds horizon_total_units")
    if horizon_total_units == 0:
        return None
    return horizon_affected_units * horizon_severity_bp // horizon_total_units


def horizon_profile_gross_required_watts(horizon_net_watts: int, horizon_loss_bp: int) -> int:
    """Gross watts the shaded row must produce for a net target."""
    validation.require_non_negative("horizon_net_watts", horizon_net_watts)
    validation.require_bp("horizon_loss_bp", horizon_loss_bp)
    if horizon_loss_bp >= validation.FULL_BP:
        raise errors.InputError("bad_value", "horizon_loss_bp leaves no net output")
    return validation.ceil_div(
        horizon_net_watts * validation.FULL_BP, validation.FULL_BP - horizon_loss_bp
    )


def horizon_profile_payback_months(
    horizon_cost_cents: int, horizon_monthly_saving_cents: int
) -> int:
    """Months for survey update savings to repay the shaded row outlay."""
    validation.require_non_negative("horizon_cost_cents", horizon_cost_cents)
    validation.require_positive("horizon_monthly_saving_cents", horizon_monthly_saving_cents)
    return validation.ceil_div(horizon_cost_cents, horizon_monthly_saving_cents)
