"""Insulation resistance arithmetic for solar PV operations.

Money is integer cents, ratios are integer basis points
(10000 bp = 100%), power is integer watts and energy is
integer watt-hours.  Figures describe the tested string;
signed margins stay signed and unknown shares are None.
"""

from solarline import errors, validation

__all__ = [
    "insulation_resistance_area_capacity_watts",
    "insulation_resistance_cost_per_kw_cents",
    "insulation_resistance_days_to_threshold",
    "insulation_resistance_energy_after_loss_wh",
    "insulation_resistance_gross_required_watts",
    "insulation_resistance_headroom_watts",
    "insulation_resistance_interval_days",
    "insulation_resistance_loss_wh",
    "insulation_resistance_payback_months",
    "insulation_resistance_share_loss_bp",
    "insulation_resistance_units_required",
    "insulation_resistance_utilisation_bp",
]


def insulation_resistance_headroom_watts(
    insulation_capacity_watts: int, insulation_committed_watts: int, insulation_reserve_watts: int
) -> int:
    """Spare string voltage after commitments and reserve for the tested string."""
    validation.require_non_negative_fields(
        insulation_capacity_watts=insulation_capacity_watts,
        insulation_committed_watts=insulation_committed_watts,
        insulation_reserve_watts=insulation_reserve_watts,
    )
    return insulation_capacity_watts - insulation_committed_watts - insulation_reserve_watts


def insulation_resistance_utilisation_bp(
    insulation_used_watts: int, insulation_capacity_watts: int
) -> int | None:
    """Share of string voltage in use by the tested string, in basis points."""
    validation.require_non_negative_fields(
        insulation_used_watts=insulation_used_watts,
        insulation_capacity_watts=insulation_capacity_watts,
    )
    return validation.ratio_bp(
        "insulation_used_watts",
        insulation_used_watts,
        "insulation_capacity_watts",
        insulation_capacity_watts,
    )


def insulation_resistance_units_required(
    insulation_target_watts: int, insulation_unit_watts: int
) -> int:
    """Whole units of tested string needed to reach a watt target."""
    validation.require_non_negative("insulation_target_watts", insulation_target_watts)
    validation.require_positive("insulation_unit_watts", insulation_unit_watts)
    return validation.ceil_div(insulation_target_watts, insulation_unit_watts)


def insulation_resistance_energy_after_loss_wh(
    insulation_gross_wh: int, insulation_loss_bp: int
) -> int:
    """Net watt-hours from the tested string after a stated loss share."""
    validation.require_non_negative("insulation_gross_wh", insulation_gross_wh)
    validation.require_bp("insulation_loss_bp", insulation_loss_bp)
    return insulation_gross_wh * (validation.FULL_BP - insulation_loss_bp) // validation.FULL_BP


def insulation_resistance_loss_wh(insulation_gross_wh: int, insulation_loss_bp: int) -> int:
    """Watt-hours lost by the tested string at a stated loss share."""
    validation.require_non_negative("insulation_gross_wh", insulation_gross_wh)
    validation.require_bp("insulation_loss_bp", insulation_loss_bp)
    return insulation_gross_wh * insulation_loss_bp // validation.FULL_BP


def insulation_resistance_days_to_threshold(
    insulation_current_units: int, insulation_threshold_units: int, insulation_units_per_day: int
) -> int:
    """Days until the tested string reaches a stated threshold."""
    validation.require_non_negative("insulation_current_units", insulation_current_units)
    validation.require_positive_fields(
        insulation_threshold_units=insulation_threshold_units,
        insulation_units_per_day=insulation_units_per_day,
    )
    if insulation_current_units >= insulation_threshold_units:
        return 0
    return validation.ceil_div(
        insulation_threshold_units - insulation_current_units, insulation_units_per_day
    )


def insulation_resistance_interval_days(
    insulation_units_per_day: int, insulation_allowable_units: int
) -> int:
    """Whole days the tested string stays inside an allowance."""
    validation.require_positive("insulation_units_per_day", insulation_units_per_day)
    validation.require_non_negative("insulation_allowable_units", insulation_allowable_units)
    return insulation_allowable_units // insulation_units_per_day


def insulation_resistance_cost_per_kw_cents(
    insulation_total_cents: int, insulation_capacity_watts: int
) -> int:
    """Retesting cost per kilowatt of string voltage, in cents."""
    validation.require_non_negative("insulation_total_cents", insulation_total_cents)
    validation.require_positive("insulation_capacity_watts", insulation_capacity_watts)
    return validation.ceil_div(insulation_total_cents * 1000, insulation_capacity_watts)


def insulation_resistance_area_capacity_watts(
    insulation_area_m2: int, insulation_watts_per_m2: int
) -> int:
    """Watts the string voltage carries at a stated density."""
    validation.require_non_negative_fields(
        insulation_area_m2=insulation_area_m2,
        insulation_watts_per_m2=insulation_watts_per_m2,
    )
    return insulation_area_m2 * insulation_watts_per_m2


def insulation_resistance_share_loss_bp(
    insulation_affected_units: int, insulation_total_units: int, insulation_severity_bp: int
) -> int | None:
    """Yield loss when part of the tested string fleet is affected."""
    validation.require_non_negative_fields(
        insulation_affected_units=insulation_affected_units,
        insulation_total_units=insulation_total_units,
    )
    validation.require_bp("insulation_severity_bp", insulation_severity_bp)
    if insulation_affected_units > insulation_total_units:
        raise errors.InputError(
            "bad_value", "insulation_affected_units exceeds insulation_total_units"
        )
    if insulation_total_units == 0:
        return None
    return insulation_affected_units * insulation_severity_bp // insulation_total_units


def insulation_resistance_gross_required_watts(
    insulation_net_watts: int, insulation_loss_bp: int
) -> int:
    """Gross watts the tested string must produce for a net target."""
    validation.require_non_negative("insulation_net_watts", insulation_net_watts)
    validation.require_bp("insulation_loss_bp", insulation_loss_bp)
    if insulation_loss_bp >= validation.FULL_BP:
        raise errors.InputError("bad_value", "insulation_loss_bp leaves no net output")
    return validation.ceil_div(
        insulation_net_watts * validation.FULL_BP, validation.FULL_BP - insulation_loss_bp
    )


def insulation_resistance_payback_months(
    insulation_cost_cents: int, insulation_monthly_saving_cents: int
) -> int:
    """Months for retesting savings to repay the tested string outlay."""
    validation.require_non_negative("insulation_cost_cents", insulation_cost_cents)
    validation.require_positive("insulation_monthly_saving_cents", insulation_monthly_saving_cents)
    return validation.ceil_div(insulation_cost_cents, insulation_monthly_saving_cents)
