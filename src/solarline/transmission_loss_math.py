"""Transmission loss arithmetic for solar PV operations.

Money is integer cents, ratios are integer basis points
(10000 bp = 100%), power is integer watts and energy is
integer watt-hours.  Figures describe the export line;
signed margins stay signed and unknown shares are None.
"""

from solarline import errors, validation

__all__ = [
    "transmission_loss_area_capacity_watts",
    "transmission_loss_cost_per_kw_cents",
    "transmission_loss_days_to_threshold",
    "transmission_loss_energy_after_loss_wh",
    "transmission_loss_gross_required_watts",
    "transmission_loss_headroom_watts",
    "transmission_loss_interval_days",
    "transmission_loss_loss_wh",
    "transmission_loss_payback_months",
    "transmission_loss_share_loss_bp",
    "transmission_loss_units_required",
    "transmission_loss_utilisation_bp",
]


def transmission_loss_headroom_watts(
    transmission_capacity_watts: int,
    transmission_committed_watts: int,
    transmission_reserve_watts: int,
) -> int:
    """Spare line capacity after commitments and reserve for the export line."""
    validation.require_non_negative_fields(
        transmission_capacity_watts=transmission_capacity_watts,
        transmission_committed_watts=transmission_committed_watts,
        transmission_reserve_watts=transmission_reserve_watts,
    )
    return transmission_capacity_watts - transmission_committed_watts - transmission_reserve_watts


def transmission_loss_utilisation_bp(
    transmission_used_watts: int, transmission_capacity_watts: int
) -> int | None:
    """Share of line capacity in use by the export line, in basis points."""
    validation.require_non_negative_fields(
        transmission_used_watts=transmission_used_watts,
        transmission_capacity_watts=transmission_capacity_watts,
    )
    return validation.ratio_bp(
        "transmission_used_watts",
        transmission_used_watts,
        "transmission_capacity_watts",
        transmission_capacity_watts,
    )


def transmission_loss_units_required(
    transmission_target_watts: int, transmission_unit_watts: int
) -> int:
    """Whole units of export line needed to reach a watt target."""
    validation.require_non_negative("transmission_target_watts", transmission_target_watts)
    validation.require_positive("transmission_unit_watts", transmission_unit_watts)
    return validation.ceil_div(transmission_target_watts, transmission_unit_watts)


def transmission_loss_energy_after_loss_wh(
    transmission_gross_wh: int, transmission_loss_bp: int
) -> int:
    """Net watt-hours from the export line after a stated loss share."""
    validation.require_non_negative("transmission_gross_wh", transmission_gross_wh)
    validation.require_bp("transmission_loss_bp", transmission_loss_bp)
    return transmission_gross_wh * (validation.FULL_BP - transmission_loss_bp) // validation.FULL_BP


def transmission_loss_loss_wh(transmission_gross_wh: int, transmission_loss_bp: int) -> int:
    """Watt-hours lost by the export line at a stated loss share."""
    validation.require_non_negative("transmission_gross_wh", transmission_gross_wh)
    validation.require_bp("transmission_loss_bp", transmission_loss_bp)
    return transmission_gross_wh * transmission_loss_bp // validation.FULL_BP


def transmission_loss_days_to_threshold(
    transmission_current_units: int,
    transmission_threshold_units: int,
    transmission_units_per_day: int,
) -> int:
    """Days until the export line reaches a stated threshold."""
    validation.require_non_negative("transmission_current_units", transmission_current_units)
    validation.require_positive_fields(
        transmission_threshold_units=transmission_threshold_units,
        transmission_units_per_day=transmission_units_per_day,
    )
    if transmission_current_units >= transmission_threshold_units:
        return 0
    return validation.ceil_div(
        transmission_threshold_units - transmission_current_units, transmission_units_per_day
    )


def transmission_loss_interval_days(
    transmission_units_per_day: int, transmission_allowable_units: int
) -> int:
    """Whole days the export line stays inside an allowance."""
    validation.require_positive("transmission_units_per_day", transmission_units_per_day)
    validation.require_non_negative("transmission_allowable_units", transmission_allowable_units)
    return transmission_allowable_units // transmission_units_per_day


def transmission_loss_cost_per_kw_cents(
    transmission_total_cents: int, transmission_capacity_watts: int
) -> int:
    """Conductor upgrade cost per kilowatt of line capacity, in cents."""
    validation.require_non_negative("transmission_total_cents", transmission_total_cents)
    validation.require_positive("transmission_capacity_watts", transmission_capacity_watts)
    return validation.ceil_div(transmission_total_cents * 1000, transmission_capacity_watts)


def transmission_loss_area_capacity_watts(
    transmission_area_m2: int, transmission_watts_per_m2: int
) -> int:
    """Watts the line capacity carries at a stated density."""
    validation.require_non_negative_fields(
        transmission_area_m2=transmission_area_m2,
        transmission_watts_per_m2=transmission_watts_per_m2,
    )
    return transmission_area_m2 * transmission_watts_per_m2


def transmission_loss_share_loss_bp(
    transmission_affected_units: int, transmission_total_units: int, transmission_severity_bp: int
) -> int | None:
    """Yield loss when part of the export line fleet is affected."""
    validation.require_non_negative_fields(
        transmission_affected_units=transmission_affected_units,
        transmission_total_units=transmission_total_units,
    )
    validation.require_bp("transmission_severity_bp", transmission_severity_bp)
    if transmission_affected_units > transmission_total_units:
        raise errors.InputError(
            "bad_value", "transmission_affected_units exceeds transmission_total_units"
        )
    if transmission_total_units == 0:
        return None
    return transmission_affected_units * transmission_severity_bp // transmission_total_units


def transmission_loss_gross_required_watts(
    transmission_net_watts: int, transmission_loss_bp: int
) -> int:
    """Gross watts the export line must produce for a net target."""
    validation.require_non_negative("transmission_net_watts", transmission_net_watts)
    validation.require_bp("transmission_loss_bp", transmission_loss_bp)
    if transmission_loss_bp >= validation.FULL_BP:
        raise errors.InputError("bad_value", "transmission_loss_bp leaves no net output")
    return validation.ceil_div(
        transmission_net_watts * validation.FULL_BP, validation.FULL_BP - transmission_loss_bp
    )


def transmission_loss_payback_months(
    transmission_cost_cents: int, transmission_monthly_saving_cents: int
) -> int:
    """Months for conductor upgrade savings to repay the export line outlay."""
    validation.require_non_negative("transmission_cost_cents", transmission_cost_cents)
    validation.require_positive(
        "transmission_monthly_saving_cents", transmission_monthly_saving_cents
    )
    return validation.ceil_div(transmission_cost_cents, transmission_monthly_saving_cents)
