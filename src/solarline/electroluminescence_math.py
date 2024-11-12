"""Electroluminescence imaging arithmetic for solar PV operations.

Money is integer cents, ratios are integer basis points
(10000 bp = 100%), power is integer watts and energy is
integer watt-hours.  Figures describe the imaged module;
signed margins stay signed and unknown shares are None.
"""

from solarline import errors, validation

__all__ = [
    "electroluminescence_area_capacity_watts",
    "electroluminescence_cost_per_kw_cents",
    "electroluminescence_days_to_threshold",
    "electroluminescence_energy_after_loss_wh",
    "electroluminescence_gross_required_watts",
    "electroluminescence_headroom_watts",
    "electroluminescence_interval_days",
    "electroluminescence_loss_wh",
    "electroluminescence_payback_months",
    "electroluminescence_share_loss_bp",
    "electroluminescence_units_required",
    "electroluminescence_utilisation_bp",
]


def electroluminescence_headroom_watts(
    elimage_capacity_watts: int, elimage_committed_watts: int, elimage_reserve_watts: int
) -> int:
    """Spare imaged area after commitments and reserve for the imaged module."""
    validation.require_non_negative_fields(
        elimage_capacity_watts=elimage_capacity_watts,
        elimage_committed_watts=elimage_committed_watts,
        elimage_reserve_watts=elimage_reserve_watts,
    )
    return elimage_capacity_watts - elimage_committed_watts - elimage_reserve_watts


def electroluminescence_utilisation_bp(
    elimage_used_watts: int, elimage_capacity_watts: int
) -> int | None:
    """Share of imaged area in use by the imaged module, in basis points."""
    validation.require_non_negative_fields(
        elimage_used_watts=elimage_used_watts,
        elimage_capacity_watts=elimage_capacity_watts,
    )
    return validation.ratio_bp(
        "elimage_used_watts", elimage_used_watts, "elimage_capacity_watts", elimage_capacity_watts
    )


def electroluminescence_units_required(elimage_target_watts: int, elimage_unit_watts: int) -> int:
    """Whole units of imaged module needed to reach a watt target."""
    validation.require_non_negative("elimage_target_watts", elimage_target_watts)
    validation.require_positive("elimage_unit_watts", elimage_unit_watts)
    return validation.ceil_div(elimage_target_watts, elimage_unit_watts)


def electroluminescence_energy_after_loss_wh(elimage_gross_wh: int, elimage_loss_bp: int) -> int:
    """Net watt-hours from the imaged module after a stated loss share."""
    validation.require_non_negative("elimage_gross_wh", elimage_gross_wh)
    validation.require_bp("elimage_loss_bp", elimage_loss_bp)
    return elimage_gross_wh * (validation.FULL_BP - elimage_loss_bp) // validation.FULL_BP


def electroluminescence_loss_wh(elimage_gross_wh: int, elimage_loss_bp: int) -> int:
    """Watt-hours lost by the imaged module at a stated loss share."""
    validation.require_non_negative("elimage_gross_wh", elimage_gross_wh)
    validation.require_bp("elimage_loss_bp", elimage_loss_bp)
    return elimage_gross_wh * elimage_loss_bp // validation.FULL_BP


def electroluminescence_days_to_threshold(
    elimage_current_units: int, elimage_threshold_units: int, elimage_units_per_day: int
) -> int:
    """Days until the imaged module reaches a stated threshold."""
    validation.require_non_negative("elimage_current_units", elimage_current_units)
    validation.require_positive_fields(
        elimage_threshold_units=elimage_threshold_units,
        elimage_units_per_day=elimage_units_per_day,
    )
    if elimage_current_units >= elimage_threshold_units:
        return 0
    return validation.ceil_div(
        elimage_threshold_units - elimage_current_units, elimage_units_per_day
    )


def electroluminescence_interval_days(
    elimage_units_per_day: int, elimage_allowable_units: int
) -> int:
    """Whole days the imaged module stays inside an allowance."""
    validation.require_positive("elimage_units_per_day", elimage_units_per_day)
    validation.require_non_negative("elimage_allowable_units", elimage_allowable_units)
    return elimage_allowable_units // elimage_units_per_day


def electroluminescence_cost_per_kw_cents(
    elimage_total_cents: int, elimage_capacity_watts: int
) -> int:
    """Camera hire cost per kilowatt of imaged area, in cents."""
    validation.require_non_negative("elimage_total_cents", elimage_total_cents)
    validation.require_positive("elimage_capacity_watts", elimage_capacity_watts)
    return validation.ceil_div(elimage_total_cents * 1000, elimage_capacity_watts)


def electroluminescence_area_capacity_watts(elimage_area_m2: int, elimage_watts_per_m2: int) -> int:
    """Watts the imaged area carries at a stated density."""
    validation.require_non_negative_fields(
        elimage_area_m2=elimage_area_m2,
        elimage_watts_per_m2=elimage_watts_per_m2,
    )
    return elimage_area_m2 * elimage_watts_per_m2


def electroluminescence_share_loss_bp(
    elimage_affected_units: int, elimage_total_units: int, elimage_severity_bp: int
) -> int | None:
    """Yield loss when part of the imaged module fleet is affected."""
    validation.require_non_negative_fields(
        elimage_affected_units=elimage_affected_units,
        elimage_total_units=elimage_total_units,
    )
    validation.require_bp("elimage_severity_bp", elimage_severity_bp)
    if elimage_affected_units > elimage_total_units:
        raise errors.InputError("bad_value", "elimage_affected_units exceeds elimage_total_units")
    if elimage_total_units == 0:
        return None
    return elimage_affected_units * elimage_severity_bp // elimage_total_units


def electroluminescence_gross_required_watts(elimage_net_watts: int, elimage_loss_bp: int) -> int:
    """Gross watts the imaged module must produce for a net target."""
    validation.require_non_negative("elimage_net_watts", elimage_net_watts)
    validation.require_bp("elimage_loss_bp", elimage_loss_bp)
    if elimage_loss_bp >= validation.FULL_BP:
        raise errors.InputError("bad_value", "elimage_loss_bp leaves no net output")
    return validation.ceil_div(
        elimage_net_watts * validation.FULL_BP, validation.FULL_BP - elimage_loss_bp
    )


def electroluminescence_payback_months(
    elimage_cost_cents: int, elimage_monthly_saving_cents: int
) -> int:
    """Months for camera hire savings to repay the imaged module outlay."""
    validation.require_non_negative("elimage_cost_cents", elimage_cost_cents)
    validation.require_positive("elimage_monthly_saving_cents", elimage_monthly_saving_cents)
    return validation.ceil_div(elimage_cost_cents, elimage_monthly_saving_cents)
