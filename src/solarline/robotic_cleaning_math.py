"""Robotic cleaning arithmetic for solar PV operations.

Money is integer cents, ratios are integer basis points
(10000 bp = 100%), power is integer watts and energy is
integer watt-hours.  Figures describe the cleaning robot;
signed margins stay signed and unknown shares are None.
"""

from solarline import errors, validation

__all__ = [
    "robotic_cleaning_area_capacity_watts",
    "robotic_cleaning_cost_per_kw_cents",
    "robotic_cleaning_days_to_threshold",
    "robotic_cleaning_energy_after_loss_wh",
    "robotic_cleaning_gross_required_watts",
    "robotic_cleaning_headroom_watts",
    "robotic_cleaning_interval_days",
    "robotic_cleaning_loss_wh",
    "robotic_cleaning_payback_months",
    "robotic_cleaning_share_loss_bp",
    "robotic_cleaning_units_required",
    "robotic_cleaning_utilisation_bp",
]


def robotic_cleaning_headroom_watts(
    robot_capacity_watts: int, robot_committed_watts: int, robot_reserve_watts: int
) -> int:
    """Spare cleaned area after commitments and reserve for the cleaning robot."""
    validation.require_non_negative_fields(
        robot_capacity_watts=robot_capacity_watts,
        robot_committed_watts=robot_committed_watts,
        robot_reserve_watts=robot_reserve_watts,
    )
    return robot_capacity_watts - robot_committed_watts - robot_reserve_watts


def robotic_cleaning_utilisation_bp(robot_used_watts: int, robot_capacity_watts: int) -> int | None:
    """Share of cleaned area in use by the cleaning robot, in basis points."""
    validation.require_non_negative_fields(
        robot_used_watts=robot_used_watts,
        robot_capacity_watts=robot_capacity_watts,
    )
    return validation.ratio_bp(
        "robot_used_watts", robot_used_watts, "robot_capacity_watts", robot_capacity_watts
    )


def robotic_cleaning_units_required(robot_target_watts: int, robot_unit_watts: int) -> int:
    """Whole units of cleaning robot needed to reach a watt target."""
    validation.require_non_negative("robot_target_watts", robot_target_watts)
    validation.require_positive("robot_unit_watts", robot_unit_watts)
    return validation.ceil_div(robot_target_watts, robot_unit_watts)


def robotic_cleaning_energy_after_loss_wh(robot_gross_wh: int, robot_loss_bp: int) -> int:
    """Net watt-hours from the cleaning robot after a stated loss share."""
    validation.require_non_negative("robot_gross_wh", robot_gross_wh)
    validation.require_bp("robot_loss_bp", robot_loss_bp)
    return robot_gross_wh * (validation.FULL_BP - robot_loss_bp) // validation.FULL_BP


def robotic_cleaning_loss_wh(robot_gross_wh: int, robot_loss_bp: int) -> int:
    """Watt-hours lost by the cleaning robot at a stated loss share."""
    validation.require_non_negative("robot_gross_wh", robot_gross_wh)
    validation.require_bp("robot_loss_bp", robot_loss_bp)
    return robot_gross_wh * robot_loss_bp // validation.FULL_BP


def robotic_cleaning_days_to_threshold(
    robot_current_units: int, robot_threshold_units: int, robot_units_per_day: int
) -> int:
    """Days until the cleaning robot reaches a stated threshold."""
    validation.require_non_negative("robot_current_units", robot_current_units)
    validation.require_positive_fields(
        robot_threshold_units=robot_threshold_units,
        robot_units_per_day=robot_units_per_day,
    )
    if robot_current_units >= robot_threshold_units:
        return 0
    return validation.ceil_div(robot_threshold_units - robot_current_units, robot_units_per_day)


def robotic_cleaning_interval_days(robot_units_per_day: int, robot_allowable_units: int) -> int:
    """Whole days the cleaning robot stays inside an allowance."""
    validation.require_positive("robot_units_per_day", robot_units_per_day)
    validation.require_non_negative("robot_allowable_units", robot_allowable_units)
    return robot_allowable_units // robot_units_per_day


def robotic_cleaning_cost_per_kw_cents(robot_total_cents: int, robot_capacity_watts: int) -> int:
    """Brush replacement cost per kilowatt of cleaned area, in cents."""
    validation.require_non_negative("robot_total_cents", robot_total_cents)
    validation.require_positive("robot_capacity_watts", robot_capacity_watts)
    return validation.ceil_div(robot_total_cents * 1000, robot_capacity_watts)


def robotic_cleaning_area_capacity_watts(robot_area_m2: int, robot_watts_per_m2: int) -> int:
    """Watts the cleaned area carries at a stated density."""
    validation.require_non_negative_fields(
        robot_area_m2=robot_area_m2,
        robot_watts_per_m2=robot_watts_per_m2,
    )
    return robot_area_m2 * robot_watts_per_m2


def robotic_cleaning_share_loss_bp(
    robot_affected_units: int, robot_total_units: int, robot_severity_bp: int
) -> int | None:
    """Yield loss when part of the cleaning robot fleet is affected."""
    validation.require_non_negative_fields(
        robot_affected_units=robot_affected_units,
        robot_total_units=robot_total_units,
    )
    validation.require_bp("robot_severity_bp", robot_severity_bp)
    if robot_affected_units > robot_total_units:
        raise errors.InputError("bad_value", "robot_affected_units exceeds robot_total_units")
    if robot_total_units == 0:
        return None
    return robot_affected_units * robot_severity_bp // robot_total_units


def robotic_cleaning_gross_required_watts(robot_net_watts: int, robot_loss_bp: int) -> int:
    """Gross watts the cleaning robot must produce for a net target."""
    validation.require_non_negative("robot_net_watts", robot_net_watts)
    validation.require_bp("robot_loss_bp", robot_loss_bp)
    if robot_loss_bp >= validation.FULL_BP:
        raise errors.InputError("bad_value", "robot_loss_bp leaves no net output")
    return validation.ceil_div(
        robot_net_watts * validation.FULL_BP, validation.FULL_BP - robot_loss_bp
    )


def robotic_cleaning_payback_months(robot_cost_cents: int, robot_monthly_saving_cents: int) -> int:
    """Months for brush replacement savings to repay the cleaning robot outlay."""
    validation.require_non_negative("robot_cost_cents", robot_cost_cents)
    validation.require_positive("robot_monthly_saving_cents", robot_monthly_saving_cents)
    return validation.ceil_div(robot_cost_cents, robot_monthly_saving_cents)
