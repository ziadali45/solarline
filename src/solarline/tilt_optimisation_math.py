"""Tilt optimisation arithmetic for solar PV operations.

Money is integer cents, ratios are integer basis points
(10000 bp = 100%), power is integer watts and energy is
integer watt-hours.  Figures describe the tilted row;
signed margins stay signed and unknown shares are None.
"""

from solarline import errors, validation

__all__ = [
    "tilt_optimisation_area_capacity_watts",
    "tilt_optimisation_cost_per_kw_cents",
    "tilt_optimisation_days_to_threshold",
    "tilt_optimisation_energy_after_loss_wh",
    "tilt_optimisation_gross_required_watts",
    "tilt_optimisation_headroom_watts",
    "tilt_optimisation_interval_days",
    "tilt_optimisation_loss_wh",
    "tilt_optimisation_payback_months",
    "tilt_optimisation_share_loss_bp",
    "tilt_optimisation_units_required",
    "tilt_optimisation_utilisation_bp",
]


def tilt_optimisation_headroom_watts(
    tilt_capacity_watts: int, tilt_committed_watts: int, tilt_reserve_watts: int
) -> int:
    """Spare row area after commitments and reserve for the tilted row."""
    validation.require_non_negative_fields(
        tilt_capacity_watts=tilt_capacity_watts,
        tilt_committed_watts=tilt_committed_watts,
        tilt_reserve_watts=tilt_reserve_watts,
    )
    return tilt_capacity_watts - tilt_committed_watts - tilt_reserve_watts


def tilt_optimisation_utilisation_bp(tilt_used_watts: int, tilt_capacity_watts: int) -> int | None:
    """Share of row area in use by the tilted row, in basis points."""
    validation.require_non_negative_fields(
        tilt_used_watts=tilt_used_watts,
        tilt_capacity_watts=tilt_capacity_watts,
    )
    return validation.ratio_bp(
        "tilt_used_watts", tilt_used_watts, "tilt_capacity_watts", tilt_capacity_watts
    )


def tilt_optimisation_units_required(tilt_target_watts: int, tilt_unit_watts: int) -> int:
    """Whole units of tilted row needed to reach a watt target."""
    validation.require_non_negative("tilt_target_watts", tilt_target_watts)
    validation.require_positive("tilt_unit_watts", tilt_unit_watts)
    return validation.ceil_div(tilt_target_watts, tilt_unit_watts)


def tilt_optimisation_energy_after_loss_wh(tilt_gross_wh: int, tilt_loss_bp: int) -> int:
    """Net watt-hours from the tilted row after a stated loss share."""
    validation.require_non_negative("tilt_gross_wh", tilt_gross_wh)
    validation.require_bp("tilt_loss_bp", tilt_loss_bp)
    return tilt_gross_wh * (validation.FULL_BP - tilt_loss_bp) // validation.FULL_BP


def tilt_optimisation_loss_wh(tilt_gross_wh: int, tilt_loss_bp: int) -> int:
    """Watt-hours lost by the tilted row at a stated loss share."""
    validation.require_non_negative("tilt_gross_wh", tilt_gross_wh)
    validation.require_bp("tilt_loss_bp", tilt_loss_bp)
    return tilt_gross_wh * tilt_loss_bp // validation.FULL_BP


def tilt_optimisation_days_to_threshold(
    tilt_current_units: int, tilt_threshold_units: int, tilt_units_per_day: int
) -> int:
    """Days until the tilted row reaches a stated threshold."""
    validation.require_non_negative("tilt_current_units", tilt_current_units)
    validation.require_positive_fields(
        tilt_threshold_units=tilt_threshold_units,
        tilt_units_per_day=tilt_units_per_day,
    )
    if tilt_current_units >= tilt_threshold_units:
        return 0
    return validation.ceil_div(tilt_threshold_units - tilt_current_units, tilt_units_per_day)


def tilt_optimisation_interval_days(tilt_units_per_day: int, tilt_allowable_units: int) -> int:
    """Whole days the tilted row stays inside an allowance."""
    validation.require_positive("tilt_units_per_day", tilt_units_per_day)
    validation.require_non_negative("tilt_allowable_units", tilt_allowable_units)
    return tilt_allowable_units // tilt_units_per_day


def tilt_optimisation_cost_per_kw_cents(tilt_total_cents: int, tilt_capacity_watts: int) -> int:
    """Racking adjustment cost per kilowatt of row area, in cents."""
    validation.require_non_negative("tilt_total_cents", tilt_total_cents)
    validation.require_positive("tilt_capacity_watts", tilt_capacity_watts)
    return validation.ceil_div(tilt_total_cents * 1000, tilt_capacity_watts)


def tilt_optimisation_area_capacity_watts(tilt_area_m2: int, tilt_watts_per_m2: int) -> int:
    """Watts the row area carries at a stated density."""
    validation.require_non_negative_fields(
        tilt_area_m2=tilt_area_m2,
        tilt_watts_per_m2=tilt_watts_per_m2,
    )
    return tilt_area_m2 * tilt_watts_per_m2


def tilt_optimisation_share_loss_bp(
    tilt_affected_units: int, tilt_total_units: int, tilt_severity_bp: int
) -> int | None:
    """Yield loss when part of the tilted row fleet is affected."""
    validation.require_non_negative_fields(
        tilt_affected_units=tilt_affected_units,
        tilt_total_units=tilt_total_units,
    )
    validation.require_bp("tilt_severity_bp", tilt_severity_bp)
    if tilt_affected_units > tilt_total_units:
        raise errors.InputError("bad_value", "tilt_affected_units exceeds tilt_total_units")
    if tilt_total_units == 0:
        return None
    return tilt_affected_units * tilt_severity_bp // tilt_total_units


def tilt_optimisation_gross_required_watts(tilt_net_watts: int, tilt_loss_bp: int) -> int:
    """Gross watts the tilted row must produce for a net target."""
    validation.require_non_negative("tilt_net_watts", tilt_net_watts)
    validation.require_bp("tilt_loss_bp", tilt_loss_bp)
    if tilt_loss_bp >= validation.FULL_BP:
        raise errors.InputError("bad_value", "tilt_loss_bp leaves no net output")
    return validation.ceil_div(
        tilt_net_watts * validation.FULL_BP, validation.FULL_BP - tilt_loss_bp
    )


def tilt_optimisation_payback_months(tilt_cost_cents: int, tilt_monthly_saving_cents: int) -> int:
    """Months for racking adjustment savings to repay the tilted row outlay."""
    validation.require_non_negative("tilt_cost_cents", tilt_cost_cents)
    validation.require_positive("tilt_monthly_saving_cents", tilt_monthly_saving_cents)
    return validation.ceil_div(tilt_cost_cents, tilt_monthly_saving_cents)
