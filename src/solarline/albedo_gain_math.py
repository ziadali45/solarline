"""Albedo gain arithmetic for solar PV operations.

Money is integer cents, ratios are integer basis points
(10000 bp = 100%), power is integer watts and energy is
integer watt-hours.  Figures describe the reflective ground;
signed margins stay signed and unknown shares are None.
"""

from solarline import errors, validation

__all__ = [
    "albedo_gain_area_capacity_watts",
    "albedo_gain_cost_per_kw_cents",
    "albedo_gain_days_to_threshold",
    "albedo_gain_energy_after_loss_wh",
    "albedo_gain_gross_required_watts",
    "albedo_gain_headroom_watts",
    "albedo_gain_interval_days",
    "albedo_gain_loss_wh",
    "albedo_gain_payback_months",
    "albedo_gain_share_loss_bp",
    "albedo_gain_units_required",
    "albedo_gain_utilisation_bp",
]


def albedo_gain_headroom_watts(
    albedo_capacity_watts: int, albedo_committed_watts: int, albedo_reserve_watts: int
) -> int:
    """Spare treated area after commitments and reserve for the reflective ground."""
    validation.require_non_negative_fields(
        albedo_capacity_watts=albedo_capacity_watts,
        albedo_committed_watts=albedo_committed_watts,
        albedo_reserve_watts=albedo_reserve_watts,
    )
    return albedo_capacity_watts - albedo_committed_watts - albedo_reserve_watts


def albedo_gain_utilisation_bp(albedo_used_watts: int, albedo_capacity_watts: int) -> int | None:
    """Share of treated area in use by the reflective ground, in basis points."""
    validation.require_non_negative_fields(
        albedo_used_watts=albedo_used_watts,
        albedo_capacity_watts=albedo_capacity_watts,
    )
    return validation.ratio_bp(
        "albedo_used_watts", albedo_used_watts, "albedo_capacity_watts", albedo_capacity_watts
    )


def albedo_gain_units_required(albedo_target_watts: int, albedo_unit_watts: int) -> int:
    """Whole units of reflective ground needed to reach a watt target."""
    validation.require_non_negative("albedo_target_watts", albedo_target_watts)
    validation.require_positive("albedo_unit_watts", albedo_unit_watts)
    return validation.ceil_div(albedo_target_watts, albedo_unit_watts)


def albedo_gain_energy_after_loss_wh(albedo_gross_wh: int, albedo_loss_bp: int) -> int:
    """Net watt-hours from the reflective ground after a stated loss share."""
    validation.require_non_negative("albedo_gross_wh", albedo_gross_wh)
    validation.require_bp("albedo_loss_bp", albedo_loss_bp)
    return albedo_gross_wh * (validation.FULL_BP - albedo_loss_bp) // validation.FULL_BP


def albedo_gain_loss_wh(albedo_gross_wh: int, albedo_loss_bp: int) -> int:
    """Watt-hours lost by the reflective ground at a stated loss share."""
    validation.require_non_negative("albedo_gross_wh", albedo_gross_wh)
    validation.require_bp("albedo_loss_bp", albedo_loss_bp)
    return albedo_gross_wh * albedo_loss_bp // validation.FULL_BP


def albedo_gain_days_to_threshold(
    albedo_current_units: int, albedo_threshold_units: int, albedo_units_per_day: int
) -> int:
    """Days until the reflective ground reaches a stated threshold."""
    validation.require_non_negative("albedo_current_units", albedo_current_units)
    validation.require_positive_fields(
        albedo_threshold_units=albedo_threshold_units,
        albedo_units_per_day=albedo_units_per_day,
    )
    if albedo_current_units >= albedo_threshold_units:
        return 0
    return validation.ceil_div(albedo_threshold_units - albedo_current_units, albedo_units_per_day)


def albedo_gain_interval_days(albedo_units_per_day: int, albedo_allowable_units: int) -> int:
    """Whole days the reflective ground stays inside an allowance."""
    validation.require_positive("albedo_units_per_day", albedo_units_per_day)
    validation.require_non_negative("albedo_allowable_units", albedo_allowable_units)
    return albedo_allowable_units // albedo_units_per_day


def albedo_gain_cost_per_kw_cents(albedo_total_cents: int, albedo_capacity_watts: int) -> int:
    """Ground covering cost per kilowatt of treated area, in cents."""
    validation.require_non_negative("albedo_total_cents", albedo_total_cents)
    validation.require_positive("albedo_capacity_watts", albedo_capacity_watts)
    return validation.ceil_div(albedo_total_cents * 1000, albedo_capacity_watts)


def albedo_gain_area_capacity_watts(albedo_area_m2: int, albedo_watts_per_m2: int) -> int:
    """Watts the treated area carries at a stated density."""
    validation.require_non_negative_fields(
        albedo_area_m2=albedo_area_m2,
        albedo_watts_per_m2=albedo_watts_per_m2,
    )
    return albedo_area_m2 * albedo_watts_per_m2


def albedo_gain_share_loss_bp(
    albedo_affected_units: int, albedo_total_units: int, albedo_severity_bp: int
) -> int | None:
    """Yield loss when part of the reflective ground fleet is affected."""
    validation.require_non_negative_fields(
        albedo_affected_units=albedo_affected_units,
        albedo_total_units=albedo_total_units,
    )
    validation.require_bp("albedo_severity_bp", albedo_severity_bp)
    if albedo_affected_units > albedo_total_units:
        raise errors.InputError("bad_value", "albedo_affected_units exceeds albedo_total_units")
    if albedo_total_units == 0:
        return None
    return albedo_affected_units * albedo_severity_bp // albedo_total_units


def albedo_gain_gross_required_watts(albedo_net_watts: int, albedo_loss_bp: int) -> int:
    """Gross watts the reflective ground must produce for a net target."""
    validation.require_non_negative("albedo_net_watts", albedo_net_watts)
    validation.require_bp("albedo_loss_bp", albedo_loss_bp)
    if albedo_loss_bp >= validation.FULL_BP:
        raise errors.InputError("bad_value", "albedo_loss_bp leaves no net output")
    return validation.ceil_div(
        albedo_net_watts * validation.FULL_BP, validation.FULL_BP - albedo_loss_bp
    )


def albedo_gain_payback_months(albedo_cost_cents: int, albedo_monthly_saving_cents: int) -> int:
    """Months for ground covering savings to repay the reflective ground outlay."""
    validation.require_non_negative("albedo_cost_cents", albedo_cost_cents)
    validation.require_positive("albedo_monthly_saving_cents", albedo_monthly_saving_cents)
    return validation.ceil_div(albedo_cost_cents, albedo_monthly_saving_cents)
