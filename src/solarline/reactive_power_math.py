"""Reactive power support arithmetic for solar PV operations.

Money is integer cents, ratios are integer basis points
(10000 bp = 100%), power is integer watts and energy is
integer watt-hours.  Figures describe the inverter fleet;
signed margins stay signed and unknown shares are None.
"""

from solarline import errors, validation

__all__ = [
    "reactive_power_area_capacity_watts",
    "reactive_power_cost_per_kw_cents",
    "reactive_power_days_to_threshold",
    "reactive_power_energy_after_loss_wh",
    "reactive_power_gross_required_watts",
    "reactive_power_headroom_watts",
    "reactive_power_interval_days",
    "reactive_power_loss_wh",
    "reactive_power_payback_months",
    "reactive_power_share_loss_bp",
    "reactive_power_units_required",
    "reactive_power_utilisation_bp",
]


def reactive_power_headroom_watts(
    reactive_capacity_watts: int, reactive_committed_watts: int, reactive_reserve_watts: int
) -> int:
    """Spare apparent capacity after commitments and reserve for the inverter fleet."""
    validation.require_non_negative_fields(
        reactive_capacity_watts=reactive_capacity_watts,
        reactive_committed_watts=reactive_committed_watts,
        reactive_reserve_watts=reactive_reserve_watts,
    )
    return reactive_capacity_watts - reactive_committed_watts - reactive_reserve_watts


def reactive_power_utilisation_bp(
    reactive_used_watts: int, reactive_capacity_watts: int
) -> int | None:
    """Share of apparent capacity in use by the inverter fleet, in basis points."""
    validation.require_non_negative_fields(
        reactive_used_watts=reactive_used_watts,
        reactive_capacity_watts=reactive_capacity_watts,
    )
    return validation.ratio_bp(
        "reactive_used_watts",
        reactive_used_watts,
        "reactive_capacity_watts",
        reactive_capacity_watts,
    )


def reactive_power_units_required(reactive_target_watts: int, reactive_unit_watts: int) -> int:
    """Whole units of inverter fleet needed to reach a watt target."""
    validation.require_non_negative("reactive_target_watts", reactive_target_watts)
    validation.require_positive("reactive_unit_watts", reactive_unit_watts)
    return validation.ceil_div(reactive_target_watts, reactive_unit_watts)


def reactive_power_energy_after_loss_wh(reactive_gross_wh: int, reactive_loss_bp: int) -> int:
    """Net watt-hours from the inverter fleet after a stated loss share."""
    validation.require_non_negative("reactive_gross_wh", reactive_gross_wh)
    validation.require_bp("reactive_loss_bp", reactive_loss_bp)
    return reactive_gross_wh * (validation.FULL_BP - reactive_loss_bp) // validation.FULL_BP


def reactive_power_loss_wh(reactive_gross_wh: int, reactive_loss_bp: int) -> int:
    """Watt-hours lost by the inverter fleet at a stated loss share."""
    validation.require_non_negative("reactive_gross_wh", reactive_gross_wh)
    validation.require_bp("reactive_loss_bp", reactive_loss_bp)
    return reactive_gross_wh * reactive_loss_bp // validation.FULL_BP


def reactive_power_days_to_threshold(
    reactive_current_units: int, reactive_threshold_units: int, reactive_units_per_day: int
) -> int:
    """Days until the inverter fleet reaches a stated threshold."""
    validation.require_non_negative("reactive_current_units", reactive_current_units)
    validation.require_positive_fields(
        reactive_threshold_units=reactive_threshold_units,
        reactive_units_per_day=reactive_units_per_day,
    )
    if reactive_current_units >= reactive_threshold_units:
        return 0
    return validation.ceil_div(
        reactive_threshold_units - reactive_current_units, reactive_units_per_day
    )


def reactive_power_interval_days(reactive_units_per_day: int, reactive_allowable_units: int) -> int:
    """Whole days the inverter fleet stays inside an allowance."""
    validation.require_positive("reactive_units_per_day", reactive_units_per_day)
    validation.require_non_negative("reactive_allowable_units", reactive_allowable_units)
    return reactive_allowable_units // reactive_units_per_day


def reactive_power_cost_per_kw_cents(
    reactive_total_cents: int, reactive_capacity_watts: int
) -> int:
    """Compensation cost per kilowatt of apparent capacity, in cents."""
    validation.require_non_negative("reactive_total_cents", reactive_total_cents)
    validation.require_positive("reactive_capacity_watts", reactive_capacity_watts)
    return validation.ceil_div(reactive_total_cents * 1000, reactive_capacity_watts)


def reactive_power_area_capacity_watts(reactive_area_m2: int, reactive_watts_per_m2: int) -> int:
    """Watts the apparent capacity carries at a stated density."""
    validation.require_non_negative_fields(
        reactive_area_m2=reactive_area_m2,
        reactive_watts_per_m2=reactive_watts_per_m2,
    )
    return reactive_area_m2 * reactive_watts_per_m2


def reactive_power_share_loss_bp(
    reactive_affected_units: int, reactive_total_units: int, reactive_severity_bp: int
) -> int | None:
    """Yield loss when part of the inverter fleet fleet is affected."""
    validation.require_non_negative_fields(
        reactive_affected_units=reactive_affected_units,
        reactive_total_units=reactive_total_units,
    )
    validation.require_bp("reactive_severity_bp", reactive_severity_bp)
    if reactive_affected_units > reactive_total_units:
        raise errors.InputError("bad_value", "reactive_affected_units exceeds reactive_total_units")
    if reactive_total_units == 0:
        return None
    return reactive_affected_units * reactive_severity_bp // reactive_total_units


def reactive_power_gross_required_watts(reactive_net_watts: int, reactive_loss_bp: int) -> int:
    """Gross watts the inverter fleet must produce for a net target."""
    validation.require_non_negative("reactive_net_watts", reactive_net_watts)
    validation.require_bp("reactive_loss_bp", reactive_loss_bp)
    if reactive_loss_bp >= validation.FULL_BP:
        raise errors.InputError("bad_value", "reactive_loss_bp leaves no net output")
    return validation.ceil_div(
        reactive_net_watts * validation.FULL_BP, validation.FULL_BP - reactive_loss_bp
    )


def reactive_power_payback_months(
    reactive_cost_cents: int, reactive_monthly_saving_cents: int
) -> int:
    """Months for compensation savings to repay the inverter fleet outlay."""
    validation.require_non_negative("reactive_cost_cents", reactive_cost_cents)
    validation.require_positive("reactive_monthly_saving_cents", reactive_monthly_saving_cents)
    return validation.ceil_div(reactive_cost_cents, reactive_monthly_saving_cents)
