"""Time-of-use tariff arithmetic for solar PV operations.

Money is integer cents, ratios are integer basis points
(10000 bp = 100%), power is integer watts and energy is
integer watt-hours.  Figures describe the tariff window;
signed margins stay signed and unknown shares are None.
"""

from solarline import errors, validation

__all__ = [
    "time_of_use_area_capacity_watts",
    "time_of_use_cost_per_kw_cents",
    "time_of_use_days_to_threshold",
    "time_of_use_energy_after_loss_wh",
    "time_of_use_gross_required_watts",
    "time_of_use_headroom_watts",
    "time_of_use_interval_days",
    "time_of_use_loss_wh",
    "time_of_use_payback_months",
    "time_of_use_share_loss_bp",
    "time_of_use_units_required",
    "time_of_use_utilisation_bp",
]


def time_of_use_headroom_watts(
    tou_capacity_watts: int, tou_committed_watts: int, tou_reserve_watts: int
) -> int:
    """Spare shiftable load after commitments and reserve for the tariff window."""
    validation.require_non_negative_fields(
        tou_capacity_watts=tou_capacity_watts,
        tou_committed_watts=tou_committed_watts,
        tou_reserve_watts=tou_reserve_watts,
    )
    return tou_capacity_watts - tou_committed_watts - tou_reserve_watts


def time_of_use_utilisation_bp(tou_used_watts: int, tou_capacity_watts: int) -> int | None:
    """Share of shiftable load in use by the tariff window, in basis points."""
    validation.require_non_negative_fields(
        tou_used_watts=tou_used_watts,
        tou_capacity_watts=tou_capacity_watts,
    )
    return validation.ratio_bp(
        "tou_used_watts", tou_used_watts, "tou_capacity_watts", tou_capacity_watts
    )


def time_of_use_units_required(tou_target_watts: int, tou_unit_watts: int) -> int:
    """Whole units of tariff window needed to reach a watt target."""
    validation.require_non_negative("tou_target_watts", tou_target_watts)
    validation.require_positive("tou_unit_watts", tou_unit_watts)
    return validation.ceil_div(tou_target_watts, tou_unit_watts)


def time_of_use_energy_after_loss_wh(tou_gross_wh: int, tou_loss_bp: int) -> int:
    """Net watt-hours from the tariff window after a stated loss share."""
    validation.require_non_negative("tou_gross_wh", tou_gross_wh)
    validation.require_bp("tou_loss_bp", tou_loss_bp)
    return tou_gross_wh * (validation.FULL_BP - tou_loss_bp) // validation.FULL_BP


def time_of_use_loss_wh(tou_gross_wh: int, tou_loss_bp: int) -> int:
    """Watt-hours lost by the tariff window at a stated loss share."""
    validation.require_non_negative("tou_gross_wh", tou_gross_wh)
    validation.require_bp("tou_loss_bp", tou_loss_bp)
    return tou_gross_wh * tou_loss_bp // validation.FULL_BP


def time_of_use_days_to_threshold(
    tou_current_units: int, tou_threshold_units: int, tou_units_per_day: int
) -> int:
    """Days until the tariff window reaches a stated threshold."""
    validation.require_non_negative("tou_current_units", tou_current_units)
    validation.require_positive_fields(
        tou_threshold_units=tou_threshold_units,
        tou_units_per_day=tou_units_per_day,
    )
    if tou_current_units >= tou_threshold_units:
        return 0
    return validation.ceil_div(tou_threshold_units - tou_current_units, tou_units_per_day)


def time_of_use_interval_days(tou_units_per_day: int, tou_allowable_units: int) -> int:
    """Whole days the tariff window stays inside an allowance."""
    validation.require_positive("tou_units_per_day", tou_units_per_day)
    validation.require_non_negative("tou_allowable_units", tou_allowable_units)
    return tou_allowable_units // tou_units_per_day


def time_of_use_cost_per_kw_cents(tou_total_cents: int, tou_capacity_watts: int) -> int:
    """Peak energy cost per kilowatt of shiftable load, in cents."""
    validation.require_non_negative("tou_total_cents", tou_total_cents)
    validation.require_positive("tou_capacity_watts", tou_capacity_watts)
    return validation.ceil_div(tou_total_cents * 1000, tou_capacity_watts)


def time_of_use_area_capacity_watts(tou_area_m2: int, tou_watts_per_m2: int) -> int:
    """Watts the shiftable load carries at a stated density."""
    validation.require_non_negative_fields(
        tou_area_m2=tou_area_m2,
        tou_watts_per_m2=tou_watts_per_m2,
    )
    return tou_area_m2 * tou_watts_per_m2


def time_of_use_share_loss_bp(
    tou_affected_units: int, tou_total_units: int, tou_severity_bp: int
) -> int | None:
    """Yield loss when part of the tariff window fleet is affected."""
    validation.require_non_negative_fields(
        tou_affected_units=tou_affected_units,
        tou_total_units=tou_total_units,
    )
    validation.require_bp("tou_severity_bp", tou_severity_bp)
    if tou_affected_units > tou_total_units:
        raise errors.InputError("bad_value", "tou_affected_units exceeds tou_total_units")
    if tou_total_units == 0:
        return None
    return tou_affected_units * tou_severity_bp // tou_total_units


def time_of_use_gross_required_watts(tou_net_watts: int, tou_loss_bp: int) -> int:
    """Gross watts the tariff window must produce for a net target."""
    validation.require_non_negative("tou_net_watts", tou_net_watts)
    validation.require_bp("tou_loss_bp", tou_loss_bp)
    if tou_loss_bp >= validation.FULL_BP:
        raise errors.InputError("bad_value", "tou_loss_bp leaves no net output")
    return validation.ceil_div(tou_net_watts * validation.FULL_BP, validation.FULL_BP - tou_loss_bp)


def time_of_use_payback_months(tou_cost_cents: int, tou_monthly_saving_cents: int) -> int:
    """Months for peak energy savings to repay the tariff window outlay."""
    validation.require_non_negative("tou_cost_cents", tou_cost_cents)
    validation.require_positive("tou_monthly_saving_cents", tou_monthly_saving_cents)
    return validation.ceil_div(tou_cost_cents, tou_monthly_saving_cents)
