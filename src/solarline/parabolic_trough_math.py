"""Parabolic trough arithmetic for solar PV operations.

Money is integer cents, ratios are integer basis points
(10000 bp = 100%), power is integer watts and energy is
integer watt-hours.  Figures describe the collector loop;
signed margins stay signed and unknown shares are None.
"""

from solarline import errors, validation

__all__ = [
    "parabolic_trough_area_capacity_watts",
    "parabolic_trough_cost_per_kw_cents",
    "parabolic_trough_days_to_threshold",
    "parabolic_trough_energy_after_loss_wh",
    "parabolic_trough_gross_required_watts",
    "parabolic_trough_headroom_watts",
    "parabolic_trough_interval_days",
    "parabolic_trough_loss_wh",
    "parabolic_trough_payback_months",
    "parabolic_trough_share_loss_bp",
    "parabolic_trough_units_required",
    "parabolic_trough_utilisation_bp",
]


def parabolic_trough_headroom_watts(
    trough_capacity_watts: int, trough_committed_watts: int, trough_reserve_watts: int
) -> int:
    """Spare mirror area after commitments and reserve for the collector loop."""
    validation.require_non_negative_fields(
        trough_capacity_watts=trough_capacity_watts,
        trough_committed_watts=trough_committed_watts,
        trough_reserve_watts=trough_reserve_watts,
    )
    return trough_capacity_watts - trough_committed_watts - trough_reserve_watts


def parabolic_trough_utilisation_bp(
    trough_used_watts: int, trough_capacity_watts: int
) -> int | None:
    """Share of mirror area in use by the collector loop, in basis points."""
    validation.require_non_negative_fields(
        trough_used_watts=trough_used_watts,
        trough_capacity_watts=trough_capacity_watts,
    )
    return validation.ratio_bp(
        "trough_used_watts", trough_used_watts, "trough_capacity_watts", trough_capacity_watts
    )


def parabolic_trough_units_required(trough_target_watts: int, trough_unit_watts: int) -> int:
    """Whole units of collector loop needed to reach a watt target."""
    validation.require_non_negative("trough_target_watts", trough_target_watts)
    validation.require_positive("trough_unit_watts", trough_unit_watts)
    return validation.ceil_div(trough_target_watts, trough_unit_watts)


def parabolic_trough_energy_after_loss_wh(trough_gross_wh: int, trough_loss_bp: int) -> int:
    """Net watt-hours from the collector loop after a stated loss share."""
    validation.require_non_negative("trough_gross_wh", trough_gross_wh)
    validation.require_bp("trough_loss_bp", trough_loss_bp)
    return trough_gross_wh * (validation.FULL_BP - trough_loss_bp) // validation.FULL_BP


def parabolic_trough_loss_wh(trough_gross_wh: int, trough_loss_bp: int) -> int:
    """Watt-hours lost by the collector loop at a stated loss share."""
    validation.require_non_negative("trough_gross_wh", trough_gross_wh)
    validation.require_bp("trough_loss_bp", trough_loss_bp)
    return trough_gross_wh * trough_loss_bp // validation.FULL_BP


def parabolic_trough_days_to_threshold(
    trough_current_units: int, trough_threshold_units: int, trough_units_per_day: int
) -> int:
    """Days until the collector loop reaches a stated threshold."""
    validation.require_non_negative("trough_current_units", trough_current_units)
    validation.require_positive_fields(
        trough_threshold_units=trough_threshold_units,
        trough_units_per_day=trough_units_per_day,
    )
    if trough_current_units >= trough_threshold_units:
        return 0
    return validation.ceil_div(trough_threshold_units - trough_current_units, trough_units_per_day)


def parabolic_trough_interval_days(trough_units_per_day: int, trough_allowable_units: int) -> int:
    """Whole days the collector loop stays inside an allowance."""
    validation.require_positive("trough_units_per_day", trough_units_per_day)
    validation.require_non_negative("trough_allowable_units", trough_allowable_units)
    return trough_allowable_units // trough_units_per_day


def parabolic_trough_cost_per_kw_cents(trough_total_cents: int, trough_capacity_watts: int) -> int:
    """Receiver replacement cost per kilowatt of mirror area, in cents."""
    validation.require_non_negative("trough_total_cents", trough_total_cents)
    validation.require_positive("trough_capacity_watts", trough_capacity_watts)
    return validation.ceil_div(trough_total_cents * 1000, trough_capacity_watts)


def parabolic_trough_area_capacity_watts(trough_area_m2: int, trough_watts_per_m2: int) -> int:
    """Watts the mirror area carries at a stated density."""
    validation.require_non_negative_fields(
        trough_area_m2=trough_area_m2,
        trough_watts_per_m2=trough_watts_per_m2,
    )
    return trough_area_m2 * trough_watts_per_m2


def parabolic_trough_share_loss_bp(
    trough_affected_units: int, trough_total_units: int, trough_severity_bp: int
) -> int | None:
    """Yield loss when part of the collector loop fleet is affected."""
    validation.require_non_negative_fields(
        trough_affected_units=trough_affected_units,
        trough_total_units=trough_total_units,
    )
    validation.require_bp("trough_severity_bp", trough_severity_bp)
    if trough_affected_units > trough_total_units:
        raise errors.InputError("bad_value", "trough_affected_units exceeds trough_total_units")
    if trough_total_units == 0:
        return None
    return trough_affected_units * trough_severity_bp // trough_total_units


def parabolic_trough_gross_required_watts(trough_net_watts: int, trough_loss_bp: int) -> int:
    """Gross watts the collector loop must produce for a net target."""
    validation.require_non_negative("trough_net_watts", trough_net_watts)
    validation.require_bp("trough_loss_bp", trough_loss_bp)
    if trough_loss_bp >= validation.FULL_BP:
        raise errors.InputError("bad_value", "trough_loss_bp leaves no net output")
    return validation.ceil_div(
        trough_net_watts * validation.FULL_BP, validation.FULL_BP - trough_loss_bp
    )


def parabolic_trough_payback_months(
    trough_cost_cents: int, trough_monthly_saving_cents: int
) -> int:
    """Months for receiver replacement savings to repay the collector loop outlay."""
    validation.require_non_negative("trough_cost_cents", trough_cost_cents)
    validation.require_positive("trough_monthly_saving_cents", trough_monthly_saving_cents)
    return validation.ceil_div(trough_cost_cents, trough_monthly_saving_cents)
