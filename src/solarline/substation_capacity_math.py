"""Substation capacity arithmetic for solar PV operations.

Money is integer cents, ratios are integer basis points
(10000 bp = 100%), power is integer watts and energy is
integer watt-hours.  Figures describe the feeder bay;
signed margins stay signed and unknown shares are None.
"""

from solarline import errors, validation

__all__ = [
    "substation_capacity_area_capacity_watts",
    "substation_capacity_cost_per_kw_cents",
    "substation_capacity_days_to_threshold",
    "substation_capacity_energy_after_loss_wh",
    "substation_capacity_gross_required_watts",
    "substation_capacity_headroom_watts",
    "substation_capacity_interval_days",
    "substation_capacity_loss_wh",
    "substation_capacity_payback_months",
    "substation_capacity_share_loss_bp",
    "substation_capacity_units_required",
    "substation_capacity_utilisation_bp",
]


def substation_capacity_headroom_watts(
    substation_capacity_watts: int, substation_committed_watts: int, substation_reserve_watts: int
) -> int:
    """Spare export capacity after commitments and reserve for the feeder bay."""
    validation.require_non_negative_fields(
        substation_capacity_watts=substation_capacity_watts,
        substation_committed_watts=substation_committed_watts,
        substation_reserve_watts=substation_reserve_watts,
    )
    return substation_capacity_watts - substation_committed_watts - substation_reserve_watts


def substation_capacity_utilisation_bp(
    substation_used_watts: int, substation_capacity_watts: int
) -> int | None:
    """Share of export capacity in use by the feeder bay, in basis points."""
    validation.require_non_negative_fields(
        substation_used_watts=substation_used_watts,
        substation_capacity_watts=substation_capacity_watts,
    )
    return validation.ratio_bp(
        "substation_used_watts",
        substation_used_watts,
        "substation_capacity_watts",
        substation_capacity_watts,
    )


def substation_capacity_units_required(
    substation_target_watts: int, substation_unit_watts: int
) -> int:
    """Whole units of feeder bay needed to reach a watt target."""
    validation.require_non_negative("substation_target_watts", substation_target_watts)
    validation.require_positive("substation_unit_watts", substation_unit_watts)
    return validation.ceil_div(substation_target_watts, substation_unit_watts)


def substation_capacity_energy_after_loss_wh(
    substation_gross_wh: int, substation_loss_bp: int
) -> int:
    """Net watt-hours from the feeder bay after a stated loss share."""
    validation.require_non_negative("substation_gross_wh", substation_gross_wh)
    validation.require_bp("substation_loss_bp", substation_loss_bp)
    return substation_gross_wh * (validation.FULL_BP - substation_loss_bp) // validation.FULL_BP


def substation_capacity_loss_wh(substation_gross_wh: int, substation_loss_bp: int) -> int:
    """Watt-hours lost by the feeder bay at a stated loss share."""
    validation.require_non_negative("substation_gross_wh", substation_gross_wh)
    validation.require_bp("substation_loss_bp", substation_loss_bp)
    return substation_gross_wh * substation_loss_bp // validation.FULL_BP


def substation_capacity_days_to_threshold(
    substation_current_units: int, substation_threshold_units: int, substation_units_per_day: int
) -> int:
    """Days until the feeder bay reaches a stated threshold."""
    validation.require_non_negative("substation_current_units", substation_current_units)
    validation.require_positive_fields(
        substation_threshold_units=substation_threshold_units,
        substation_units_per_day=substation_units_per_day,
    )
    if substation_current_units >= substation_threshold_units:
        return 0
    return validation.ceil_div(
        substation_threshold_units - substation_current_units, substation_units_per_day
    )


def substation_capacity_interval_days(
    substation_units_per_day: int, substation_allowable_units: int
) -> int:
    """Whole days the feeder bay stays inside an allowance."""
    validation.require_positive("substation_units_per_day", substation_units_per_day)
    validation.require_non_negative("substation_allowable_units", substation_allowable_units)
    return substation_allowable_units // substation_units_per_day


def substation_capacity_cost_per_kw_cents(
    substation_total_cents: int, substation_capacity_watts: int
) -> int:
    """Switchgear service cost per kilowatt of export capacity, in cents."""
    validation.require_non_negative("substation_total_cents", substation_total_cents)
    validation.require_positive("substation_capacity_watts", substation_capacity_watts)
    return validation.ceil_div(substation_total_cents * 1000, substation_capacity_watts)


def substation_capacity_area_capacity_watts(
    substation_area_m2: int, substation_watts_per_m2: int
) -> int:
    """Watts the export capacity carries at a stated density."""
    validation.require_non_negative_fields(
        substation_area_m2=substation_area_m2,
        substation_watts_per_m2=substation_watts_per_m2,
    )
    return substation_area_m2 * substation_watts_per_m2


def substation_capacity_share_loss_bp(
    substation_affected_units: int, substation_total_units: int, substation_severity_bp: int
) -> int | None:
    """Yield loss when part of the feeder bay fleet is affected."""
    validation.require_non_negative_fields(
        substation_affected_units=substation_affected_units,
        substation_total_units=substation_total_units,
    )
    validation.require_bp("substation_severity_bp", substation_severity_bp)
    if substation_affected_units > substation_total_units:
        raise errors.InputError(
            "bad_value", "substation_affected_units exceeds substation_total_units"
        )
    if substation_total_units == 0:
        return None
    return substation_affected_units * substation_severity_bp // substation_total_units


def substation_capacity_gross_required_watts(
    substation_net_watts: int, substation_loss_bp: int
) -> int:
    """Gross watts the feeder bay must produce for a net target."""
    validation.require_non_negative("substation_net_watts", substation_net_watts)
    validation.require_bp("substation_loss_bp", substation_loss_bp)
    if substation_loss_bp >= validation.FULL_BP:
        raise errors.InputError("bad_value", "substation_loss_bp leaves no net output")
    return validation.ceil_div(
        substation_net_watts * validation.FULL_BP, validation.FULL_BP - substation_loss_bp
    )


def substation_capacity_payback_months(
    substation_cost_cents: int, substation_monthly_saving_cents: int
) -> int:
    """Months for switchgear service savings to repay the feeder bay outlay."""
    validation.require_non_negative("substation_cost_cents", substation_cost_cents)
    validation.require_positive("substation_monthly_saving_cents", substation_monthly_saving_cents)
    return validation.ceil_div(substation_cost_cents, substation_monthly_saving_cents)
