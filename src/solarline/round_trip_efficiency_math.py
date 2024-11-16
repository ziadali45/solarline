"""Round-trip efficiency arithmetic for solar PV operations.

Money is integer cents, ratios are integer basis points
(10000 bp = 100%), power is integer watts and energy is
integer watt-hours.  Figures describe the storage cycle;
signed margins stay signed and unknown shares are None.
"""

from solarline import errors, validation

__all__ = [
    "round_trip_efficiency_area_capacity_watts",
    "round_trip_efficiency_cost_per_kw_cents",
    "round_trip_efficiency_days_to_threshold",
    "round_trip_efficiency_energy_after_loss_wh",
    "round_trip_efficiency_gross_required_watts",
    "round_trip_efficiency_headroom_watts",
    "round_trip_efficiency_interval_days",
    "round_trip_efficiency_loss_wh",
    "round_trip_efficiency_payback_months",
    "round_trip_efficiency_share_loss_bp",
    "round_trip_efficiency_units_required",
    "round_trip_efficiency_utilisation_bp",
]


def round_trip_efficiency_headroom_watts(
    rte_capacity_watts: int, rte_committed_watts: int, rte_reserve_watts: int
) -> int:
    """Spare cycled energy after commitments and reserve for the storage cycle."""
    validation.require_non_negative_fields(
        rte_capacity_watts=rte_capacity_watts,
        rte_committed_watts=rte_committed_watts,
        rte_reserve_watts=rte_reserve_watts,
    )
    return rte_capacity_watts - rte_committed_watts - rte_reserve_watts


def round_trip_efficiency_utilisation_bp(
    rte_used_watts: int, rte_capacity_watts: int
) -> int | None:
    """Share of cycled energy in use by the storage cycle, in basis points."""
    validation.require_non_negative_fields(
        rte_used_watts=rte_used_watts,
        rte_capacity_watts=rte_capacity_watts,
    )
    return validation.ratio_bp(
        "rte_used_watts", rte_used_watts, "rte_capacity_watts", rte_capacity_watts
    )


def round_trip_efficiency_units_required(rte_target_watts: int, rte_unit_watts: int) -> int:
    """Whole units of storage cycle needed to reach a watt target."""
    validation.require_non_negative("rte_target_watts", rte_target_watts)
    validation.require_positive("rte_unit_watts", rte_unit_watts)
    return validation.ceil_div(rte_target_watts, rte_unit_watts)


def round_trip_efficiency_energy_after_loss_wh(rte_gross_wh: int, rte_loss_bp: int) -> int:
    """Net watt-hours from the storage cycle after a stated loss share."""
    validation.require_non_negative("rte_gross_wh", rte_gross_wh)
    validation.require_bp("rte_loss_bp", rte_loss_bp)
    return rte_gross_wh * (validation.FULL_BP - rte_loss_bp) // validation.FULL_BP


def round_trip_efficiency_loss_wh(rte_gross_wh: int, rte_loss_bp: int) -> int:
    """Watt-hours lost by the storage cycle at a stated loss share."""
    validation.require_non_negative("rte_gross_wh", rte_gross_wh)
    validation.require_bp("rte_loss_bp", rte_loss_bp)
    return rte_gross_wh * rte_loss_bp // validation.FULL_BP


def round_trip_efficiency_days_to_threshold(
    rte_current_units: int, rte_threshold_units: int, rte_units_per_day: int
) -> int:
    """Days until the storage cycle reaches a stated threshold."""
    validation.require_non_negative("rte_current_units", rte_current_units)
    validation.require_positive_fields(
        rte_threshold_units=rte_threshold_units,
        rte_units_per_day=rte_units_per_day,
    )
    if rte_current_units >= rte_threshold_units:
        return 0
    return validation.ceil_div(rte_threshold_units - rte_current_units, rte_units_per_day)


def round_trip_efficiency_interval_days(rte_units_per_day: int, rte_allowable_units: int) -> int:
    """Whole days the storage cycle stays inside an allowance."""
    validation.require_positive("rte_units_per_day", rte_units_per_day)
    validation.require_non_negative("rte_allowable_units", rte_allowable_units)
    return rte_allowable_units // rte_units_per_day


def round_trip_efficiency_cost_per_kw_cents(rte_total_cents: int, rte_capacity_watts: int) -> int:
    """Augmentation cost per kilowatt of cycled energy, in cents."""
    validation.require_non_negative("rte_total_cents", rte_total_cents)
    validation.require_positive("rte_capacity_watts", rte_capacity_watts)
    return validation.ceil_div(rte_total_cents * 1000, rte_capacity_watts)


def round_trip_efficiency_area_capacity_watts(rte_area_m2: int, rte_watts_per_m2: int) -> int:
    """Watts the cycled energy carries at a stated density."""
    validation.require_non_negative_fields(
        rte_area_m2=rte_area_m2,
        rte_watts_per_m2=rte_watts_per_m2,
    )
    return rte_area_m2 * rte_watts_per_m2


def round_trip_efficiency_share_loss_bp(
    rte_affected_units: int, rte_total_units: int, rte_severity_bp: int
) -> int | None:
    """Yield loss when part of the storage cycle fleet is affected."""
    validation.require_non_negative_fields(
        rte_affected_units=rte_affected_units,
        rte_total_units=rte_total_units,
    )
    validation.require_bp("rte_severity_bp", rte_severity_bp)
    if rte_affected_units > rte_total_units:
        raise errors.InputError("bad_value", "rte_affected_units exceeds rte_total_units")
    if rte_total_units == 0:
        return None
    return rte_affected_units * rte_severity_bp // rte_total_units


def round_trip_efficiency_gross_required_watts(rte_net_watts: int, rte_loss_bp: int) -> int:
    """Gross watts the storage cycle must produce for a net target."""
    validation.require_non_negative("rte_net_watts", rte_net_watts)
    validation.require_bp("rte_loss_bp", rte_loss_bp)
    if rte_loss_bp >= validation.FULL_BP:
        raise errors.InputError("bad_value", "rte_loss_bp leaves no net output")
    return validation.ceil_div(rte_net_watts * validation.FULL_BP, validation.FULL_BP - rte_loss_bp)


def round_trip_efficiency_payback_months(rte_cost_cents: int, rte_monthly_saving_cents: int) -> int:
    """Months for augmentation savings to repay the storage cycle outlay."""
    validation.require_non_negative("rte_cost_cents", rte_cost_cents)
    validation.require_positive("rte_monthly_saving_cents", rte_monthly_saving_cents)
    return validation.ceil_div(rte_cost_cents, rte_monthly_saving_cents)
