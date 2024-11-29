"""Drone inspection arithmetic for solar PV operations.

Money is integer cents, ratios are integer basis points
(10000 bp = 100%), power is integer watts and energy is
integer watt-hours.  Figures describe the flight sortie;
signed margins stay signed and unknown shares are None.
"""

from solarline import errors, validation

__all__ = [
    "drone_inspection_area_capacity_watts",
    "drone_inspection_cost_per_kw_cents",
    "drone_inspection_days_to_threshold",
    "drone_inspection_energy_after_loss_wh",
    "drone_inspection_gross_required_watts",
    "drone_inspection_headroom_watts",
    "drone_inspection_interval_days",
    "drone_inspection_loss_wh",
    "drone_inspection_payback_months",
    "drone_inspection_share_loss_bp",
    "drone_inspection_units_required",
    "drone_inspection_utilisation_bp",
]


def drone_inspection_headroom_watts(
    drone_capacity_watts: int, drone_committed_watts: int, drone_reserve_watts: int
) -> int:
    """Spare survey area after commitments and reserve for the flight sortie."""
    validation.require_non_negative_fields(
        drone_capacity_watts=drone_capacity_watts,
        drone_committed_watts=drone_committed_watts,
        drone_reserve_watts=drone_reserve_watts,
    )
    return drone_capacity_watts - drone_committed_watts - drone_reserve_watts


def drone_inspection_utilisation_bp(drone_used_watts: int, drone_capacity_watts: int) -> int | None:
    """Share of survey area in use by the flight sortie, in basis points."""
    validation.require_non_negative_fields(
        drone_used_watts=drone_used_watts,
        drone_capacity_watts=drone_capacity_watts,
    )
    return validation.ratio_bp(
        "drone_used_watts", drone_used_watts, "drone_capacity_watts", drone_capacity_watts
    )


def drone_inspection_units_required(drone_target_watts: int, drone_unit_watts: int) -> int:
    """Whole units of flight sortie needed to reach a watt target."""
    validation.require_non_negative("drone_target_watts", drone_target_watts)
    validation.require_positive("drone_unit_watts", drone_unit_watts)
    return validation.ceil_div(drone_target_watts, drone_unit_watts)


def drone_inspection_energy_after_loss_wh(drone_gross_wh: int, drone_loss_bp: int) -> int:
    """Net watt-hours from the flight sortie after a stated loss share."""
    validation.require_non_negative("drone_gross_wh", drone_gross_wh)
    validation.require_bp("drone_loss_bp", drone_loss_bp)
    return drone_gross_wh * (validation.FULL_BP - drone_loss_bp) // validation.FULL_BP


def drone_inspection_loss_wh(drone_gross_wh: int, drone_loss_bp: int) -> int:
    """Watt-hours lost by the flight sortie at a stated loss share."""
    validation.require_non_negative("drone_gross_wh", drone_gross_wh)
    validation.require_bp("drone_loss_bp", drone_loss_bp)
    return drone_gross_wh * drone_loss_bp // validation.FULL_BP


def drone_inspection_days_to_threshold(
    drone_current_units: int, drone_threshold_units: int, drone_units_per_day: int
) -> int:
    """Days until the flight sortie reaches a stated threshold."""
    validation.require_non_negative("drone_current_units", drone_current_units)
    validation.require_positive_fields(
        drone_threshold_units=drone_threshold_units,
        drone_units_per_day=drone_units_per_day,
    )
    if drone_current_units >= drone_threshold_units:
        return 0
    return validation.ceil_div(drone_threshold_units - drone_current_units, drone_units_per_day)


def drone_inspection_interval_days(drone_units_per_day: int, drone_allowable_units: int) -> int:
    """Whole days the flight sortie stays inside an allowance."""
    validation.require_positive("drone_units_per_day", drone_units_per_day)
    validation.require_non_negative("drone_allowable_units", drone_allowable_units)
    return drone_allowable_units // drone_units_per_day


def drone_inspection_cost_per_kw_cents(drone_total_cents: int, drone_capacity_watts: int) -> int:
    """Battery swap cost per kilowatt of survey area, in cents."""
    validation.require_non_negative("drone_total_cents", drone_total_cents)
    validation.require_positive("drone_capacity_watts", drone_capacity_watts)
    return validation.ceil_div(drone_total_cents * 1000, drone_capacity_watts)


def drone_inspection_area_capacity_watts(drone_area_m2: int, drone_watts_per_m2: int) -> int:
    """Watts the survey area carries at a stated density."""
    validation.require_non_negative_fields(
        drone_area_m2=drone_area_m2,
        drone_watts_per_m2=drone_watts_per_m2,
    )
    return drone_area_m2 * drone_watts_per_m2


def drone_inspection_share_loss_bp(
    drone_affected_units: int, drone_total_units: int, drone_severity_bp: int
) -> int | None:
    """Yield loss when part of the flight sortie fleet is affected."""
    validation.require_non_negative_fields(
        drone_affected_units=drone_affected_units,
        drone_total_units=drone_total_units,
    )
    validation.require_bp("drone_severity_bp", drone_severity_bp)
    if drone_affected_units > drone_total_units:
        raise errors.InputError("bad_value", "drone_affected_units exceeds drone_total_units")
    if drone_total_units == 0:
        return None
    return drone_affected_units * drone_severity_bp // drone_total_units


def drone_inspection_gross_required_watts(drone_net_watts: int, drone_loss_bp: int) -> int:
    """Gross watts the flight sortie must produce for a net target."""
    validation.require_non_negative("drone_net_watts", drone_net_watts)
    validation.require_bp("drone_loss_bp", drone_loss_bp)
    if drone_loss_bp >= validation.FULL_BP:
        raise errors.InputError("bad_value", "drone_loss_bp leaves no net output")
    return validation.ceil_div(
        drone_net_watts * validation.FULL_BP, validation.FULL_BP - drone_loss_bp
    )


def drone_inspection_payback_months(drone_cost_cents: int, drone_monthly_saving_cents: int) -> int:
    """Months for battery swap savings to repay the flight sortie outlay."""
    validation.require_non_negative("drone_cost_cents", drone_cost_cents)
    validation.require_positive("drone_monthly_saving_cents", drone_monthly_saving_cents)
    return validation.ceil_div(drone_cost_cents, drone_monthly_saving_cents)
