"""Spectral mismatch arithmetic for solar PV operations.

Money is integer cents, ratios are integer basis points
(10000 bp = 100%), power is integer watts and energy is
integer watt-hours.  Figures describe the reference cell;
signed margins stay signed and unknown shares are None.
"""

from solarline import errors, validation

__all__ = [
    "spectral_mismatch_area_capacity_watts",
    "spectral_mismatch_cost_per_kw_cents",
    "spectral_mismatch_days_to_threshold",
    "spectral_mismatch_energy_after_loss_wh",
    "spectral_mismatch_gross_required_watts",
    "spectral_mismatch_headroom_watts",
    "spectral_mismatch_interval_days",
    "spectral_mismatch_loss_wh",
    "spectral_mismatch_payback_months",
    "spectral_mismatch_share_loss_bp",
    "spectral_mismatch_units_required",
    "spectral_mismatch_utilisation_bp",
]


def spectral_mismatch_headroom_watts(
    spectral_capacity_watts: int, spectral_committed_watts: int, spectral_reserve_watts: int
) -> int:
    """Spare measured irradiance after commitments and reserve for the reference cell."""
    validation.require_non_negative_fields(
        spectral_capacity_watts=spectral_capacity_watts,
        spectral_committed_watts=spectral_committed_watts,
        spectral_reserve_watts=spectral_reserve_watts,
    )
    return spectral_capacity_watts - spectral_committed_watts - spectral_reserve_watts


def spectral_mismatch_utilisation_bp(
    spectral_used_watts: int, spectral_capacity_watts: int
) -> int | None:
    """Share of measured irradiance in use by the reference cell, in basis points."""
    validation.require_non_negative_fields(
        spectral_used_watts=spectral_used_watts,
        spectral_capacity_watts=spectral_capacity_watts,
    )
    return validation.ratio_bp(
        "spectral_used_watts",
        spectral_used_watts,
        "spectral_capacity_watts",
        spectral_capacity_watts,
    )


def spectral_mismatch_units_required(spectral_target_watts: int, spectral_unit_watts: int) -> int:
    """Whole units of reference cell needed to reach a watt target."""
    validation.require_non_negative("spectral_target_watts", spectral_target_watts)
    validation.require_positive("spectral_unit_watts", spectral_unit_watts)
    return validation.ceil_div(spectral_target_watts, spectral_unit_watts)


def spectral_mismatch_energy_after_loss_wh(spectral_gross_wh: int, spectral_loss_bp: int) -> int:
    """Net watt-hours from the reference cell after a stated loss share."""
    validation.require_non_negative("spectral_gross_wh", spectral_gross_wh)
    validation.require_bp("spectral_loss_bp", spectral_loss_bp)
    return spectral_gross_wh * (validation.FULL_BP - spectral_loss_bp) // validation.FULL_BP


def spectral_mismatch_loss_wh(spectral_gross_wh: int, spectral_loss_bp: int) -> int:
    """Watt-hours lost by the reference cell at a stated loss share."""
    validation.require_non_negative("spectral_gross_wh", spectral_gross_wh)
    validation.require_bp("spectral_loss_bp", spectral_loss_bp)
    return spectral_gross_wh * spectral_loss_bp // validation.FULL_BP


def spectral_mismatch_days_to_threshold(
    spectral_current_units: int, spectral_threshold_units: int, spectral_units_per_day: int
) -> int:
    """Days until the reference cell reaches a stated threshold."""
    validation.require_non_negative("spectral_current_units", spectral_current_units)
    validation.require_positive_fields(
        spectral_threshold_units=spectral_threshold_units,
        spectral_units_per_day=spectral_units_per_day,
    )
    if spectral_current_units >= spectral_threshold_units:
        return 0
    return validation.ceil_div(
        spectral_threshold_units - spectral_current_units, spectral_units_per_day
    )


def spectral_mismatch_interval_days(
    spectral_units_per_day: int, spectral_allowable_units: int
) -> int:
    """Whole days the reference cell stays inside an allowance."""
    validation.require_positive("spectral_units_per_day", spectral_units_per_day)
    validation.require_non_negative("spectral_allowable_units", spectral_allowable_units)
    return spectral_allowable_units // spectral_units_per_day


def spectral_mismatch_cost_per_kw_cents(
    spectral_total_cents: int, spectral_capacity_watts: int
) -> int:
    """Calibration cost per kilowatt of measured irradiance, in cents."""
    validation.require_non_negative("spectral_total_cents", spectral_total_cents)
    validation.require_positive("spectral_capacity_watts", spectral_capacity_watts)
    return validation.ceil_div(spectral_total_cents * 1000, spectral_capacity_watts)


def spectral_mismatch_area_capacity_watts(spectral_area_m2: int, spectral_watts_per_m2: int) -> int:
    """Watts the measured irradiance carries at a stated density."""
    validation.require_non_negative_fields(
        spectral_area_m2=spectral_area_m2,
        spectral_watts_per_m2=spectral_watts_per_m2,
    )
    return spectral_area_m2 * spectral_watts_per_m2


def spectral_mismatch_share_loss_bp(
    spectral_affected_units: int, spectral_total_units: int, spectral_severity_bp: int
) -> int | None:
    """Yield loss when part of the reference cell fleet is affected."""
    validation.require_non_negative_fields(
        spectral_affected_units=spectral_affected_units,
        spectral_total_units=spectral_total_units,
    )
    validation.require_bp("spectral_severity_bp", spectral_severity_bp)
    if spectral_affected_units > spectral_total_units:
        raise errors.InputError("bad_value", "spectral_affected_units exceeds spectral_total_units")
    if spectral_total_units == 0:
        return None
    return spectral_affected_units * spectral_severity_bp // spectral_total_units


def spectral_mismatch_gross_required_watts(spectral_net_watts: int, spectral_loss_bp: int) -> int:
    """Gross watts the reference cell must produce for a net target."""
    validation.require_non_negative("spectral_net_watts", spectral_net_watts)
    validation.require_bp("spectral_loss_bp", spectral_loss_bp)
    if spectral_loss_bp >= validation.FULL_BP:
        raise errors.InputError("bad_value", "spectral_loss_bp leaves no net output")
    return validation.ceil_div(
        spectral_net_watts * validation.FULL_BP, validation.FULL_BP - spectral_loss_bp
    )


def spectral_mismatch_payback_months(
    spectral_cost_cents: int, spectral_monthly_saving_cents: int
) -> int:
    """Months for calibration savings to repay the reference cell outlay."""
    validation.require_non_negative("spectral_cost_cents", spectral_cost_cents)
    validation.require_positive("spectral_monthly_saving_cents", spectral_monthly_saving_cents)
    return validation.ceil_div(spectral_cost_cents, spectral_monthly_saving_cents)
