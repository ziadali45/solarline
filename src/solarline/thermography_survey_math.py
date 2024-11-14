"""Thermography survey arithmetic for solar PV operations.

Money is integer cents, ratios are integer basis points
(10000 bp = 100%), power is integer watts and energy is
integer watt-hours.  Figures describe the surveyed array;
signed margins stay signed and unknown shares are None.
"""

from solarline import errors, validation

__all__ = [
    "thermography_survey_area_capacity_watts",
    "thermography_survey_cost_per_kw_cents",
    "thermography_survey_days_to_threshold",
    "thermography_survey_energy_after_loss_wh",
    "thermography_survey_gross_required_watts",
    "thermography_survey_headroom_watts",
    "thermography_survey_interval_days",
    "thermography_survey_loss_wh",
    "thermography_survey_payback_months",
    "thermography_survey_share_loss_bp",
    "thermography_survey_units_required",
    "thermography_survey_utilisation_bp",
]


def thermography_survey_headroom_watts(
    thermo_capacity_watts: int, thermo_committed_watts: int, thermo_reserve_watts: int
) -> int:
    """Spare surveyed area after commitments and reserve for the surveyed array."""
    validation.require_non_negative_fields(
        thermo_capacity_watts=thermo_capacity_watts,
        thermo_committed_watts=thermo_committed_watts,
        thermo_reserve_watts=thermo_reserve_watts,
    )
    return thermo_capacity_watts - thermo_committed_watts - thermo_reserve_watts


def thermography_survey_utilisation_bp(
    thermo_used_watts: int, thermo_capacity_watts: int
) -> int | None:
    """Share of surveyed area in use by the surveyed array, in basis points."""
    validation.require_non_negative_fields(
        thermo_used_watts=thermo_used_watts,
        thermo_capacity_watts=thermo_capacity_watts,
    )
    return validation.ratio_bp(
        "thermo_used_watts", thermo_used_watts, "thermo_capacity_watts", thermo_capacity_watts
    )


def thermography_survey_units_required(thermo_target_watts: int, thermo_unit_watts: int) -> int:
    """Whole units of surveyed array needed to reach a watt target."""
    validation.require_non_negative("thermo_target_watts", thermo_target_watts)
    validation.require_positive("thermo_unit_watts", thermo_unit_watts)
    return validation.ceil_div(thermo_target_watts, thermo_unit_watts)


def thermography_survey_energy_after_loss_wh(thermo_gross_wh: int, thermo_loss_bp: int) -> int:
    """Net watt-hours from the surveyed array after a stated loss share."""
    validation.require_non_negative("thermo_gross_wh", thermo_gross_wh)
    validation.require_bp("thermo_loss_bp", thermo_loss_bp)
    return thermo_gross_wh * (validation.FULL_BP - thermo_loss_bp) // validation.FULL_BP


def thermography_survey_loss_wh(thermo_gross_wh: int, thermo_loss_bp: int) -> int:
    """Watt-hours lost by the surveyed array at a stated loss share."""
    validation.require_non_negative("thermo_gross_wh", thermo_gross_wh)
    validation.require_bp("thermo_loss_bp", thermo_loss_bp)
    return thermo_gross_wh * thermo_loss_bp // validation.FULL_BP


def thermography_survey_days_to_threshold(
    thermo_current_units: int, thermo_threshold_units: int, thermo_units_per_day: int
) -> int:
    """Days until the surveyed array reaches a stated threshold."""
    validation.require_non_negative("thermo_current_units", thermo_current_units)
    validation.require_positive_fields(
        thermo_threshold_units=thermo_threshold_units,
        thermo_units_per_day=thermo_units_per_day,
    )
    if thermo_current_units >= thermo_threshold_units:
        return 0
    return validation.ceil_div(thermo_threshold_units - thermo_current_units, thermo_units_per_day)


def thermography_survey_interval_days(
    thermo_units_per_day: int, thermo_allowable_units: int
) -> int:
    """Whole days the surveyed array stays inside an allowance."""
    validation.require_positive("thermo_units_per_day", thermo_units_per_day)
    validation.require_non_negative("thermo_allowable_units", thermo_allowable_units)
    return thermo_allowable_units // thermo_units_per_day


def thermography_survey_cost_per_kw_cents(
    thermo_total_cents: int, thermo_capacity_watts: int
) -> int:
    """Camera hire cost per kilowatt of surveyed area, in cents."""
    validation.require_non_negative("thermo_total_cents", thermo_total_cents)
    validation.require_positive("thermo_capacity_watts", thermo_capacity_watts)
    return validation.ceil_div(thermo_total_cents * 1000, thermo_capacity_watts)


def thermography_survey_area_capacity_watts(thermo_area_m2: int, thermo_watts_per_m2: int) -> int:
    """Watts the surveyed area carries at a stated density."""
    validation.require_non_negative_fields(
        thermo_area_m2=thermo_area_m2,
        thermo_watts_per_m2=thermo_watts_per_m2,
    )
    return thermo_area_m2 * thermo_watts_per_m2


def thermography_survey_share_loss_bp(
    thermo_affected_units: int, thermo_total_units: int, thermo_severity_bp: int
) -> int | None:
    """Yield loss when part of the surveyed array fleet is affected."""
    validation.require_non_negative_fields(
        thermo_affected_units=thermo_affected_units,
        thermo_total_units=thermo_total_units,
    )
    validation.require_bp("thermo_severity_bp", thermo_severity_bp)
    if thermo_affected_units > thermo_total_units:
        raise errors.InputError("bad_value", "thermo_affected_units exceeds thermo_total_units")
    if thermo_total_units == 0:
        return None
    return thermo_affected_units * thermo_severity_bp // thermo_total_units


def thermography_survey_gross_required_watts(thermo_net_watts: int, thermo_loss_bp: int) -> int:
    """Gross watts the surveyed array must produce for a net target."""
    validation.require_non_negative("thermo_net_watts", thermo_net_watts)
    validation.require_bp("thermo_loss_bp", thermo_loss_bp)
    if thermo_loss_bp >= validation.FULL_BP:
        raise errors.InputError("bad_value", "thermo_loss_bp leaves no net output")
    return validation.ceil_div(
        thermo_net_watts * validation.FULL_BP, validation.FULL_BP - thermo_loss_bp
    )


def thermography_survey_payback_months(
    thermo_cost_cents: int, thermo_monthly_saving_cents: int
) -> int:
    """Months for camera hire savings to repay the surveyed array outlay."""
    validation.require_non_negative("thermo_cost_cents", thermo_cost_cents)
    validation.require_positive("thermo_monthly_saving_cents", thermo_monthly_saving_cents)
    return validation.ceil_div(thermo_cost_cents, thermo_monthly_saving_cents)
