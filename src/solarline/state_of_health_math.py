"""Battery state of health arithmetic for solar PV operations.

Money is integer cents, ratios are integer basis points
(10000 bp = 100%), power is integer watts and energy is
integer watt-hours.  Figures describe the battery rack;
signed margins stay signed and unknown shares are None.
"""

from solarline import errors, validation

__all__ = [
    "state_of_health_area_capacity_watts",
    "state_of_health_cost_per_kw_cents",
    "state_of_health_days_to_threshold",
    "state_of_health_energy_after_loss_wh",
    "state_of_health_gross_required_watts",
    "state_of_health_headroom_watts",
    "state_of_health_interval_days",
    "state_of_health_loss_wh",
    "state_of_health_payback_months",
    "state_of_health_share_loss_bp",
    "state_of_health_units_required",
    "state_of_health_utilisation_bp",
]


def state_of_health_headroom_watts(
    soh_capacity_watts: int, soh_committed_watts: int, soh_reserve_watts: int
) -> int:
    """Spare usable capacity after commitments and reserve for the battery rack."""
    validation.require_non_negative_fields(
        soh_capacity_watts=soh_capacity_watts,
        soh_committed_watts=soh_committed_watts,
        soh_reserve_watts=soh_reserve_watts,
    )
    return soh_capacity_watts - soh_committed_watts - soh_reserve_watts


def state_of_health_utilisation_bp(soh_used_watts: int, soh_capacity_watts: int) -> int | None:
    """Share of usable capacity in use by the battery rack, in basis points."""
    validation.require_non_negative_fields(
        soh_used_watts=soh_used_watts,
        soh_capacity_watts=soh_capacity_watts,
    )
    return validation.ratio_bp(
        "soh_used_watts", soh_used_watts, "soh_capacity_watts", soh_capacity_watts
    )


def state_of_health_units_required(soh_target_watts: int, soh_unit_watts: int) -> int:
    """Whole units of battery rack needed to reach a watt target."""
    validation.require_non_negative("soh_target_watts", soh_target_watts)
    validation.require_positive("soh_unit_watts", soh_unit_watts)
    return validation.ceil_div(soh_target_watts, soh_unit_watts)


def state_of_health_energy_after_loss_wh(soh_gross_wh: int, soh_loss_bp: int) -> int:
    """Net watt-hours from the battery rack after a stated loss share."""
    validation.require_non_negative("soh_gross_wh", soh_gross_wh)
    validation.require_bp("soh_loss_bp", soh_loss_bp)
    return soh_gross_wh * (validation.FULL_BP - soh_loss_bp) // validation.FULL_BP


def state_of_health_loss_wh(soh_gross_wh: int, soh_loss_bp: int) -> int:
    """Watt-hours lost by the battery rack at a stated loss share."""
    validation.require_non_negative("soh_gross_wh", soh_gross_wh)
    validation.require_bp("soh_loss_bp", soh_loss_bp)
    return soh_gross_wh * soh_loss_bp // validation.FULL_BP


def state_of_health_days_to_threshold(
    soh_current_units: int, soh_threshold_units: int, soh_units_per_day: int
) -> int:
    """Days until the battery rack reaches a stated threshold."""
    validation.require_non_negative("soh_current_units", soh_current_units)
    validation.require_positive_fields(
        soh_threshold_units=soh_threshold_units,
        soh_units_per_day=soh_units_per_day,
    )
    if soh_current_units >= soh_threshold_units:
        return 0
    return validation.ceil_div(soh_threshold_units - soh_current_units, soh_units_per_day)


def state_of_health_interval_days(soh_units_per_day: int, soh_allowable_units: int) -> int:
    """Whole days the battery rack stays inside an allowance."""
    validation.require_positive("soh_units_per_day", soh_units_per_day)
    validation.require_non_negative("soh_allowable_units", soh_allowable_units)
    return soh_allowable_units // soh_units_per_day


def state_of_health_cost_per_kw_cents(soh_total_cents: int, soh_capacity_watts: int) -> int:
    """Capacity test cost per kilowatt of usable capacity, in cents."""
    validation.require_non_negative("soh_total_cents", soh_total_cents)
    validation.require_positive("soh_capacity_watts", soh_capacity_watts)
    return validation.ceil_div(soh_total_cents * 1000, soh_capacity_watts)


def state_of_health_area_capacity_watts(soh_area_m2: int, soh_watts_per_m2: int) -> int:
    """Watts the usable capacity carries at a stated density."""
    validation.require_non_negative_fields(
        soh_area_m2=soh_area_m2,
        soh_watts_per_m2=soh_watts_per_m2,
    )
    return soh_area_m2 * soh_watts_per_m2


def state_of_health_share_loss_bp(
    soh_affected_units: int, soh_total_units: int, soh_severity_bp: int
) -> int | None:
    """Yield loss when part of the battery rack fleet is affected."""
    validation.require_non_negative_fields(
        soh_affected_units=soh_affected_units,
        soh_total_units=soh_total_units,
    )
    validation.require_bp("soh_severity_bp", soh_severity_bp)
    if soh_affected_units > soh_total_units:
        raise errors.InputError("bad_value", "soh_affected_units exceeds soh_total_units")
    if soh_total_units == 0:
        return None
    return soh_affected_units * soh_severity_bp // soh_total_units


def state_of_health_gross_required_watts(soh_net_watts: int, soh_loss_bp: int) -> int:
    """Gross watts the battery rack must produce for a net target."""
    validation.require_non_negative("soh_net_watts", soh_net_watts)
    validation.require_bp("soh_loss_bp", soh_loss_bp)
    if soh_loss_bp >= validation.FULL_BP:
        raise errors.InputError("bad_value", "soh_loss_bp leaves no net output")
    return validation.ceil_div(soh_net_watts * validation.FULL_BP, validation.FULL_BP - soh_loss_bp)


def state_of_health_payback_months(soh_cost_cents: int, soh_monthly_saving_cents: int) -> int:
    """Months for capacity test savings to repay the battery rack outlay."""
    validation.require_non_negative("soh_cost_cents", soh_cost_cents)
    validation.require_positive("soh_monthly_saving_cents", soh_monthly_saving_cents)
    return validation.ceil_div(soh_cost_cents, soh_monthly_saving_cents)
