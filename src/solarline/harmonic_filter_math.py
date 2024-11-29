"""Harmonic filter arithmetic for solar PV operations.

Money is integer cents, ratios are integer basis points
(10000 bp = 100%), power is integer watts and energy is
integer watt-hours.  Figures describe the filter bank;
signed margins stay signed and unknown shares are None.
"""

from solarline import errors, validation

__all__ = [
    "harmonic_filter_area_capacity_watts",
    "harmonic_filter_cost_per_kw_cents",
    "harmonic_filter_days_to_threshold",
    "harmonic_filter_energy_after_loss_wh",
    "harmonic_filter_gross_required_watts",
    "harmonic_filter_headroom_watts",
    "harmonic_filter_interval_days",
    "harmonic_filter_loss_wh",
    "harmonic_filter_payback_months",
    "harmonic_filter_share_loss_bp",
    "harmonic_filter_units_required",
    "harmonic_filter_utilisation_bp",
]


def harmonic_filter_headroom_watts(
    harmonic_capacity_watts: int, harmonic_committed_watts: int, harmonic_reserve_watts: int
) -> int:
    """Spare filtered capacity after commitments and reserve for the filter bank."""
    validation.require_non_negative_fields(
        harmonic_capacity_watts=harmonic_capacity_watts,
        harmonic_committed_watts=harmonic_committed_watts,
        harmonic_reserve_watts=harmonic_reserve_watts,
    )
    return harmonic_capacity_watts - harmonic_committed_watts - harmonic_reserve_watts


def harmonic_filter_utilisation_bp(
    harmonic_used_watts: int, harmonic_capacity_watts: int
) -> int | None:
    """Share of filtered capacity in use by the filter bank, in basis points."""
    validation.require_non_negative_fields(
        harmonic_used_watts=harmonic_used_watts,
        harmonic_capacity_watts=harmonic_capacity_watts,
    )
    return validation.ratio_bp(
        "harmonic_used_watts",
        harmonic_used_watts,
        "harmonic_capacity_watts",
        harmonic_capacity_watts,
    )


def harmonic_filter_units_required(harmonic_target_watts: int, harmonic_unit_watts: int) -> int:
    """Whole units of filter bank needed to reach a watt target."""
    validation.require_non_negative("harmonic_target_watts", harmonic_target_watts)
    validation.require_positive("harmonic_unit_watts", harmonic_unit_watts)
    return validation.ceil_div(harmonic_target_watts, harmonic_unit_watts)


def harmonic_filter_energy_after_loss_wh(harmonic_gross_wh: int, harmonic_loss_bp: int) -> int:
    """Net watt-hours from the filter bank after a stated loss share."""
    validation.require_non_negative("harmonic_gross_wh", harmonic_gross_wh)
    validation.require_bp("harmonic_loss_bp", harmonic_loss_bp)
    return harmonic_gross_wh * (validation.FULL_BP - harmonic_loss_bp) // validation.FULL_BP


def harmonic_filter_loss_wh(harmonic_gross_wh: int, harmonic_loss_bp: int) -> int:
    """Watt-hours lost by the filter bank at a stated loss share."""
    validation.require_non_negative("harmonic_gross_wh", harmonic_gross_wh)
    validation.require_bp("harmonic_loss_bp", harmonic_loss_bp)
    return harmonic_gross_wh * harmonic_loss_bp // validation.FULL_BP


def harmonic_filter_days_to_threshold(
    harmonic_current_units: int, harmonic_threshold_units: int, harmonic_units_per_day: int
) -> int:
    """Days until the filter bank reaches a stated threshold."""
    validation.require_non_negative("harmonic_current_units", harmonic_current_units)
    validation.require_positive_fields(
        harmonic_threshold_units=harmonic_threshold_units,
        harmonic_units_per_day=harmonic_units_per_day,
    )
    if harmonic_current_units >= harmonic_threshold_units:
        return 0
    return validation.ceil_div(
        harmonic_threshold_units - harmonic_current_units, harmonic_units_per_day
    )


def harmonic_filter_interval_days(
    harmonic_units_per_day: int, harmonic_allowable_units: int
) -> int:
    """Whole days the filter bank stays inside an allowance."""
    validation.require_positive("harmonic_units_per_day", harmonic_units_per_day)
    validation.require_non_negative("harmonic_allowable_units", harmonic_allowable_units)
    return harmonic_allowable_units // harmonic_units_per_day


def harmonic_filter_cost_per_kw_cents(
    harmonic_total_cents: int, harmonic_capacity_watts: int
) -> int:
    """Capacitor replacement cost per kilowatt of filtered capacity, in cents."""
    validation.require_non_negative("harmonic_total_cents", harmonic_total_cents)
    validation.require_positive("harmonic_capacity_watts", harmonic_capacity_watts)
    return validation.ceil_div(harmonic_total_cents * 1000, harmonic_capacity_watts)


def harmonic_filter_area_capacity_watts(harmonic_area_m2: int, harmonic_watts_per_m2: int) -> int:
    """Watts the filtered capacity carries at a stated density."""
    validation.require_non_negative_fields(
        harmonic_area_m2=harmonic_area_m2,
        harmonic_watts_per_m2=harmonic_watts_per_m2,
    )
    return harmonic_area_m2 * harmonic_watts_per_m2


def harmonic_filter_share_loss_bp(
    harmonic_affected_units: int, harmonic_total_units: int, harmonic_severity_bp: int
) -> int | None:
    """Yield loss when part of the filter bank fleet is affected."""
    validation.require_non_negative_fields(
        harmonic_affected_units=harmonic_affected_units,
        harmonic_total_units=harmonic_total_units,
    )
    validation.require_bp("harmonic_severity_bp", harmonic_severity_bp)
    if harmonic_affected_units > harmonic_total_units:
        raise errors.InputError("bad_value", "harmonic_affected_units exceeds harmonic_total_units")
    if harmonic_total_units == 0:
        return None
    return harmonic_affected_units * harmonic_severity_bp // harmonic_total_units


def harmonic_filter_gross_required_watts(harmonic_net_watts: int, harmonic_loss_bp: int) -> int:
    """Gross watts the filter bank must produce for a net target."""
    validation.require_non_negative("harmonic_net_watts", harmonic_net_watts)
    validation.require_bp("harmonic_loss_bp", harmonic_loss_bp)
    if harmonic_loss_bp >= validation.FULL_BP:
        raise errors.InputError("bad_value", "harmonic_loss_bp leaves no net output")
    return validation.ceil_div(
        harmonic_net_watts * validation.FULL_BP, validation.FULL_BP - harmonic_loss_bp
    )


def harmonic_filter_payback_months(
    harmonic_cost_cents: int, harmonic_monthly_saving_cents: int
) -> int:
    """Months for capacitor replacement savings to repay the filter bank outlay."""
    validation.require_non_negative("harmonic_cost_cents", harmonic_cost_cents)
    validation.require_positive("harmonic_monthly_saving_cents", harmonic_monthly_saving_cents)
    return validation.ceil_div(harmonic_cost_cents, harmonic_monthly_saving_cents)
