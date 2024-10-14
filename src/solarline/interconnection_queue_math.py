"""Interconnection queue arithmetic for solar PV operations.

Money is integer cents, ratios are integer basis points
(10000 bp = 100%), power is integer watts and energy is
integer watt-hours.  Figures describe the queue position;
signed margins stay signed and unknown shares are None.
"""

from solarline import errors, validation

__all__ = [
    "interconnection_queue_area_capacity_watts",
    "interconnection_queue_cost_per_kw_cents",
    "interconnection_queue_days_to_threshold",
    "interconnection_queue_energy_after_loss_wh",
    "interconnection_queue_gross_required_watts",
    "interconnection_queue_headroom_watts",
    "interconnection_queue_interval_days",
    "interconnection_queue_loss_wh",
    "interconnection_queue_payback_months",
    "interconnection_queue_share_loss_bp",
    "interconnection_queue_units_required",
    "interconnection_queue_utilisation_bp",
]


def interconnection_queue_headroom_watts(
    queue_capacity_watts: int, queue_committed_watts: int, queue_reserve_watts: int
) -> int:
    """Spare study capacity after commitments and reserve for the queue position."""
    validation.require_non_negative_fields(
        queue_capacity_watts=queue_capacity_watts,
        queue_committed_watts=queue_committed_watts,
        queue_reserve_watts=queue_reserve_watts,
    )
    return queue_capacity_watts - queue_committed_watts - queue_reserve_watts


def interconnection_queue_utilisation_bp(
    queue_used_watts: int, queue_capacity_watts: int
) -> int | None:
    """Share of study capacity in use by the queue position, in basis points."""
    validation.require_non_negative_fields(
        queue_used_watts=queue_used_watts,
        queue_capacity_watts=queue_capacity_watts,
    )
    return validation.ratio_bp(
        "queue_used_watts", queue_used_watts, "queue_capacity_watts", queue_capacity_watts
    )


def interconnection_queue_units_required(queue_target_watts: int, queue_unit_watts: int) -> int:
    """Whole units of queue position needed to reach a watt target."""
    validation.require_non_negative("queue_target_watts", queue_target_watts)
    validation.require_positive("queue_unit_watts", queue_unit_watts)
    return validation.ceil_div(queue_target_watts, queue_unit_watts)


def interconnection_queue_energy_after_loss_wh(queue_gross_wh: int, queue_loss_bp: int) -> int:
    """Net watt-hours from the queue position after a stated loss share."""
    validation.require_non_negative("queue_gross_wh", queue_gross_wh)
    validation.require_bp("queue_loss_bp", queue_loss_bp)
    return queue_gross_wh * (validation.FULL_BP - queue_loss_bp) // validation.FULL_BP


def interconnection_queue_loss_wh(queue_gross_wh: int, queue_loss_bp: int) -> int:
    """Watt-hours lost by the queue position at a stated loss share."""
    validation.require_non_negative("queue_gross_wh", queue_gross_wh)
    validation.require_bp("queue_loss_bp", queue_loss_bp)
    return queue_gross_wh * queue_loss_bp // validation.FULL_BP


def interconnection_queue_days_to_threshold(
    queue_current_units: int, queue_threshold_units: int, queue_units_per_day: int
) -> int:
    """Days until the queue position reaches a stated threshold."""
    validation.require_non_negative("queue_current_units", queue_current_units)
    validation.require_positive_fields(
        queue_threshold_units=queue_threshold_units,
        queue_units_per_day=queue_units_per_day,
    )
    if queue_current_units >= queue_threshold_units:
        return 0
    return validation.ceil_div(queue_threshold_units - queue_current_units, queue_units_per_day)


def interconnection_queue_interval_days(
    queue_units_per_day: int, queue_allowable_units: int
) -> int:
    """Whole days the queue position stays inside an allowance."""
    validation.require_positive("queue_units_per_day", queue_units_per_day)
    validation.require_non_negative("queue_allowable_units", queue_allowable_units)
    return queue_allowable_units // queue_units_per_day


def interconnection_queue_cost_per_kw_cents(
    queue_total_cents: int, queue_capacity_watts: int
) -> int:
    """Study deposit cost per kilowatt of study capacity, in cents."""
    validation.require_non_negative("queue_total_cents", queue_total_cents)
    validation.require_positive("queue_capacity_watts", queue_capacity_watts)
    return validation.ceil_div(queue_total_cents * 1000, queue_capacity_watts)


def interconnection_queue_area_capacity_watts(queue_area_m2: int, queue_watts_per_m2: int) -> int:
    """Watts the study capacity carries at a stated density."""
    validation.require_non_negative_fields(
        queue_area_m2=queue_area_m2,
        queue_watts_per_m2=queue_watts_per_m2,
    )
    return queue_area_m2 * queue_watts_per_m2


def interconnection_queue_share_loss_bp(
    queue_affected_units: int, queue_total_units: int, queue_severity_bp: int
) -> int | None:
    """Yield loss when part of the queue position fleet is affected."""
    validation.require_non_negative_fields(
        queue_affected_units=queue_affected_units,
        queue_total_units=queue_total_units,
    )
    validation.require_bp("queue_severity_bp", queue_severity_bp)
    if queue_affected_units > queue_total_units:
        raise errors.InputError("bad_value", "queue_affected_units exceeds queue_total_units")
    if queue_total_units == 0:
        return None
    return queue_affected_units * queue_severity_bp // queue_total_units


def interconnection_queue_gross_required_watts(queue_net_watts: int, queue_loss_bp: int) -> int:
    """Gross watts the queue position must produce for a net target."""
    validation.require_non_negative("queue_net_watts", queue_net_watts)
    validation.require_bp("queue_loss_bp", queue_loss_bp)
    if queue_loss_bp >= validation.FULL_BP:
        raise errors.InputError("bad_value", "queue_loss_bp leaves no net output")
    return validation.ceil_div(
        queue_net_watts * validation.FULL_BP, validation.FULL_BP - queue_loss_bp
    )


def interconnection_queue_payback_months(
    queue_cost_cents: int, queue_monthly_saving_cents: int
) -> int:
    """Months for study deposit savings to repay the queue position outlay."""
    validation.require_non_negative("queue_cost_cents", queue_cost_cents)
    validation.require_positive("queue_monthly_saving_cents", queue_monthly_saving_cents)
    return validation.ceil_div(queue_cost_cents, queue_monthly_saving_cents)
