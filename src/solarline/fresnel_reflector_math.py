"""Fresnel reflector arithmetic for solar PV operations.

Money is integer cents, ratios are integer basis points
(10000 bp = 100%), power is integer watts and energy is
integer watt-hours.  Figures describe the mirror row;
signed margins stay signed and unknown shares are None.
"""

from solarline import errors, validation

__all__ = [
    "fresnel_reflector_area_capacity_watts",
    "fresnel_reflector_cost_per_kw_cents",
    "fresnel_reflector_days_to_threshold",
    "fresnel_reflector_energy_after_loss_wh",
    "fresnel_reflector_gross_required_watts",
    "fresnel_reflector_headroom_watts",
    "fresnel_reflector_interval_days",
    "fresnel_reflector_loss_wh",
    "fresnel_reflector_payback_months",
    "fresnel_reflector_share_loss_bp",
    "fresnel_reflector_units_required",
    "fresnel_reflector_utilisation_bp",
]


def fresnel_reflector_headroom_watts(
    fresnel_capacity_watts: int, fresnel_committed_watts: int, fresnel_reserve_watts: int
) -> int:
    """Spare reflector area after commitments and reserve for the mirror row."""
    validation.require_non_negative_fields(
        fresnel_capacity_watts=fresnel_capacity_watts,
        fresnel_committed_watts=fresnel_committed_watts,
        fresnel_reserve_watts=fresnel_reserve_watts,
    )
    return fresnel_capacity_watts - fresnel_committed_watts - fresnel_reserve_watts


def fresnel_reflector_utilisation_bp(
    fresnel_used_watts: int, fresnel_capacity_watts: int
) -> int | None:
    """Share of reflector area in use by the mirror row, in basis points."""
    validation.require_non_negative_fields(
        fresnel_used_watts=fresnel_used_watts,
        fresnel_capacity_watts=fresnel_capacity_watts,
    )
    return validation.ratio_bp(
        "fresnel_used_watts", fresnel_used_watts, "fresnel_capacity_watts", fresnel_capacity_watts
    )


def fresnel_reflector_units_required(fresnel_target_watts: int, fresnel_unit_watts: int) -> int:
    """Whole units of mirror row needed to reach a watt target."""
    validation.require_non_negative("fresnel_target_watts", fresnel_target_watts)
    validation.require_positive("fresnel_unit_watts", fresnel_unit_watts)
    return validation.ceil_div(fresnel_target_watts, fresnel_unit_watts)


def fresnel_reflector_energy_after_loss_wh(fresnel_gross_wh: int, fresnel_loss_bp: int) -> int:
    """Net watt-hours from the mirror row after a stated loss share."""
    validation.require_non_negative("fresnel_gross_wh", fresnel_gross_wh)
    validation.require_bp("fresnel_loss_bp", fresnel_loss_bp)
    return fresnel_gross_wh * (validation.FULL_BP - fresnel_loss_bp) // validation.FULL_BP


def fresnel_reflector_loss_wh(fresnel_gross_wh: int, fresnel_loss_bp: int) -> int:
    """Watt-hours lost by the mirror row at a stated loss share."""
    validation.require_non_negative("fresnel_gross_wh", fresnel_gross_wh)
    validation.require_bp("fresnel_loss_bp", fresnel_loss_bp)
    return fresnel_gross_wh * fresnel_loss_bp // validation.FULL_BP


def fresnel_reflector_days_to_threshold(
    fresnel_current_units: int, fresnel_threshold_units: int, fresnel_units_per_day: int
) -> int:
    """Days until the mirror row reaches a stated threshold."""
    validation.require_non_negative("fresnel_current_units", fresnel_current_units)
    validation.require_positive_fields(
        fresnel_threshold_units=fresnel_threshold_units,
        fresnel_units_per_day=fresnel_units_per_day,
    )
    if fresnel_current_units >= fresnel_threshold_units:
        return 0
    return validation.ceil_div(
        fresnel_threshold_units - fresnel_current_units, fresnel_units_per_day
    )


def fresnel_reflector_interval_days(
    fresnel_units_per_day: int, fresnel_allowable_units: int
) -> int:
    """Whole days the mirror row stays inside an allowance."""
    validation.require_positive("fresnel_units_per_day", fresnel_units_per_day)
    validation.require_non_negative("fresnel_allowable_units", fresnel_allowable_units)
    return fresnel_allowable_units // fresnel_units_per_day


def fresnel_reflector_cost_per_kw_cents(
    fresnel_total_cents: int, fresnel_capacity_watts: int
) -> int:
    """Drive maintenance cost per kilowatt of reflector area, in cents."""
    validation.require_non_negative("fresnel_total_cents", fresnel_total_cents)
    validation.require_positive("fresnel_capacity_watts", fresnel_capacity_watts)
    return validation.ceil_div(fresnel_total_cents * 1000, fresnel_capacity_watts)


def fresnel_reflector_area_capacity_watts(fresnel_area_m2: int, fresnel_watts_per_m2: int) -> int:
    """Watts the reflector area carries at a stated density."""
    validation.require_non_negative_fields(
        fresnel_area_m2=fresnel_area_m2,
        fresnel_watts_per_m2=fresnel_watts_per_m2,
    )
    return fresnel_area_m2 * fresnel_watts_per_m2


def fresnel_reflector_share_loss_bp(
    fresnel_affected_units: int, fresnel_total_units: int, fresnel_severity_bp: int
) -> int | None:
    """Yield loss when part of the mirror row fleet is affected."""
    validation.require_non_negative_fields(
        fresnel_affected_units=fresnel_affected_units,
        fresnel_total_units=fresnel_total_units,
    )
    validation.require_bp("fresnel_severity_bp", fresnel_severity_bp)
    if fresnel_affected_units > fresnel_total_units:
        raise errors.InputError("bad_value", "fresnel_affected_units exceeds fresnel_total_units")
    if fresnel_total_units == 0:
        return None
    return fresnel_affected_units * fresnel_severity_bp // fresnel_total_units


def fresnel_reflector_gross_required_watts(fresnel_net_watts: int, fresnel_loss_bp: int) -> int:
    """Gross watts the mirror row must produce for a net target."""
    validation.require_non_negative("fresnel_net_watts", fresnel_net_watts)
    validation.require_bp("fresnel_loss_bp", fresnel_loss_bp)
    if fresnel_loss_bp >= validation.FULL_BP:
        raise errors.InputError("bad_value", "fresnel_loss_bp leaves no net output")
    return validation.ceil_div(
        fresnel_net_watts * validation.FULL_BP, validation.FULL_BP - fresnel_loss_bp
    )


def fresnel_reflector_payback_months(
    fresnel_cost_cents: int, fresnel_monthly_saving_cents: int
) -> int:
    """Months for drive maintenance savings to repay the mirror row outlay."""
    validation.require_non_negative("fresnel_cost_cents", fresnel_cost_cents)
    validation.require_positive("fresnel_monthly_saving_cents", fresnel_monthly_saving_cents)
    return validation.ceil_div(fresnel_cost_cents, fresnel_monthly_saving_cents)
