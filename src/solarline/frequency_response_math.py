"""Frequency response arithmetic for solar PV operations.

Money is integer cents, ratios are integer basis points
(10000 bp = 100%), power is integer watts and energy is
integer watt-hours.  Figures describe the response unit;
signed margins stay signed and unknown shares are None.
"""

from solarline import errors, validation

__all__ = [
    "frequency_response_area_capacity_watts",
    "frequency_response_cost_per_kw_cents",
    "frequency_response_days_to_threshold",
    "frequency_response_energy_after_loss_wh",
    "frequency_response_gross_required_watts",
    "frequency_response_headroom_watts",
    "frequency_response_interval_days",
    "frequency_response_loss_wh",
    "frequency_response_payback_months",
    "frequency_response_share_loss_bp",
    "frequency_response_units_required",
    "frequency_response_utilisation_bp",
]


def frequency_response_headroom_watts(
    freq_capacity_watts: int, freq_committed_watts: int, freq_reserve_watts: int
) -> int:
    """Spare reserved capacity after commitments and reserve for the response unit."""
    validation.require_non_negative_fields(
        freq_capacity_watts=freq_capacity_watts,
        freq_committed_watts=freq_committed_watts,
        freq_reserve_watts=freq_reserve_watts,
    )
    return freq_capacity_watts - freq_committed_watts - freq_reserve_watts


def frequency_response_utilisation_bp(freq_used_watts: int, freq_capacity_watts: int) -> int | None:
    """Share of reserved capacity in use by the response unit, in basis points."""
    validation.require_non_negative_fields(
        freq_used_watts=freq_used_watts,
        freq_capacity_watts=freq_capacity_watts,
    )
    return validation.ratio_bp(
        "freq_used_watts", freq_used_watts, "freq_capacity_watts", freq_capacity_watts
    )


def frequency_response_units_required(freq_target_watts: int, freq_unit_watts: int) -> int:
    """Whole units of response unit needed to reach a watt target."""
    validation.require_non_negative("freq_target_watts", freq_target_watts)
    validation.require_positive("freq_unit_watts", freq_unit_watts)
    return validation.ceil_div(freq_target_watts, freq_unit_watts)


def frequency_response_energy_after_loss_wh(freq_gross_wh: int, freq_loss_bp: int) -> int:
    """Net watt-hours from the response unit after a stated loss share."""
    validation.require_non_negative("freq_gross_wh", freq_gross_wh)
    validation.require_bp("freq_loss_bp", freq_loss_bp)
    return freq_gross_wh * (validation.FULL_BP - freq_loss_bp) // validation.FULL_BP


def frequency_response_loss_wh(freq_gross_wh: int, freq_loss_bp: int) -> int:
    """Watt-hours lost by the response unit at a stated loss share."""
    validation.require_non_negative("freq_gross_wh", freq_gross_wh)
    validation.require_bp("freq_loss_bp", freq_loss_bp)
    return freq_gross_wh * freq_loss_bp // validation.FULL_BP


def frequency_response_days_to_threshold(
    freq_current_units: int, freq_threshold_units: int, freq_units_per_day: int
) -> int:
    """Days until the response unit reaches a stated threshold."""
    validation.require_non_negative("freq_current_units", freq_current_units)
    validation.require_positive_fields(
        freq_threshold_units=freq_threshold_units,
        freq_units_per_day=freq_units_per_day,
    )
    if freq_current_units >= freq_threshold_units:
        return 0
    return validation.ceil_div(freq_threshold_units - freq_current_units, freq_units_per_day)


def frequency_response_interval_days(freq_units_per_day: int, freq_allowable_units: int) -> int:
    """Whole days the response unit stays inside an allowance."""
    validation.require_positive("freq_units_per_day", freq_units_per_day)
    validation.require_non_negative("freq_allowable_units", freq_allowable_units)
    return freq_allowable_units // freq_units_per_day


def frequency_response_cost_per_kw_cents(freq_total_cents: int, freq_capacity_watts: int) -> int:
    """Availability payment cost per kilowatt of reserved capacity, in cents."""
    validation.require_non_negative("freq_total_cents", freq_total_cents)
    validation.require_positive("freq_capacity_watts", freq_capacity_watts)
    return validation.ceil_div(freq_total_cents * 1000, freq_capacity_watts)


def frequency_response_area_capacity_watts(freq_area_m2: int, freq_watts_per_m2: int) -> int:
    """Watts the reserved capacity carries at a stated density."""
    validation.require_non_negative_fields(
        freq_area_m2=freq_area_m2,
        freq_watts_per_m2=freq_watts_per_m2,
    )
    return freq_area_m2 * freq_watts_per_m2


def frequency_response_share_loss_bp(
    freq_affected_units: int, freq_total_units: int, freq_severity_bp: int
) -> int | None:
    """Yield loss when part of the response unit fleet is affected."""
    validation.require_non_negative_fields(
        freq_affected_units=freq_affected_units,
        freq_total_units=freq_total_units,
    )
    validation.require_bp("freq_severity_bp", freq_severity_bp)
    if freq_affected_units > freq_total_units:
        raise errors.InputError("bad_value", "freq_affected_units exceeds freq_total_units")
    if freq_total_units == 0:
        return None
    return freq_affected_units * freq_severity_bp // freq_total_units


def frequency_response_gross_required_watts(freq_net_watts: int, freq_loss_bp: int) -> int:
    """Gross watts the response unit must produce for a net target."""
    validation.require_non_negative("freq_net_watts", freq_net_watts)
    validation.require_bp("freq_loss_bp", freq_loss_bp)
    if freq_loss_bp >= validation.FULL_BP:
        raise errors.InputError("bad_value", "freq_loss_bp leaves no net output")
    return validation.ceil_div(
        freq_net_watts * validation.FULL_BP, validation.FULL_BP - freq_loss_bp
    )


def frequency_response_payback_months(freq_cost_cents: int, freq_monthly_saving_cents: int) -> int:
    """Months for availability payment savings to repay the response unit outlay."""
    validation.require_non_negative("freq_cost_cents", freq_cost_cents)
    validation.require_positive("freq_monthly_saving_cents", freq_monthly_saving_cents)
    return validation.ceil_div(freq_cost_cents, freq_monthly_saving_cents)
