"""Cable thermal rating arithmetic for solar PV operations.

Money is integer cents, ratios are integer basis points
(10000 bp = 100%), power is integer watts and energy is
integer watt-hours.  Figures describe the cable run;
signed margins stay signed and unknown shares are None.
"""

from solarline import errors, validation

__all__ = [
    "cable_thermal_rating_area_capacity_watts",
    "cable_thermal_rating_cost_per_kw_cents",
    "cable_thermal_rating_days_to_threshold",
    "cable_thermal_rating_energy_after_loss_wh",
    "cable_thermal_rating_gross_required_watts",
    "cable_thermal_rating_headroom_watts",
    "cable_thermal_rating_interval_days",
    "cable_thermal_rating_loss_wh",
    "cable_thermal_rating_payback_months",
    "cable_thermal_rating_share_loss_bp",
    "cable_thermal_rating_units_required",
    "cable_thermal_rating_utilisation_bp",
]


def cable_thermal_rating_headroom_watts(
    cablerating_capacity_watts: int,
    cablerating_committed_watts: int,
    cablerating_reserve_watts: int,
) -> int:
    """Spare cable capacity after commitments and reserve for the cable run."""
    validation.require_non_negative_fields(
        cablerating_capacity_watts=cablerating_capacity_watts,
        cablerating_committed_watts=cablerating_committed_watts,
        cablerating_reserve_watts=cablerating_reserve_watts,
    )
    return cablerating_capacity_watts - cablerating_committed_watts - cablerating_reserve_watts


def cable_thermal_rating_utilisation_bp(
    cablerating_used_watts: int, cablerating_capacity_watts: int
) -> int | None:
    """Share of cable capacity in use by the cable run, in basis points."""
    validation.require_non_negative_fields(
        cablerating_used_watts=cablerating_used_watts,
        cablerating_capacity_watts=cablerating_capacity_watts,
    )
    return validation.ratio_bp(
        "cablerating_used_watts",
        cablerating_used_watts,
        "cablerating_capacity_watts",
        cablerating_capacity_watts,
    )


def cable_thermal_rating_units_required(
    cablerating_target_watts: int, cablerating_unit_watts: int
) -> int:
    """Whole units of cable run needed to reach a watt target."""
    validation.require_non_negative("cablerating_target_watts", cablerating_target_watts)
    validation.require_positive("cablerating_unit_watts", cablerating_unit_watts)
    return validation.ceil_div(cablerating_target_watts, cablerating_unit_watts)


def cable_thermal_rating_energy_after_loss_wh(
    cablerating_gross_wh: int, cablerating_loss_bp: int
) -> int:
    """Net watt-hours from the cable run after a stated loss share."""
    validation.require_non_negative("cablerating_gross_wh", cablerating_gross_wh)
    validation.require_bp("cablerating_loss_bp", cablerating_loss_bp)
    return cablerating_gross_wh * (validation.FULL_BP - cablerating_loss_bp) // validation.FULL_BP


def cable_thermal_rating_loss_wh(cablerating_gross_wh: int, cablerating_loss_bp: int) -> int:
    """Watt-hours lost by the cable run at a stated loss share."""
    validation.require_non_negative("cablerating_gross_wh", cablerating_gross_wh)
    validation.require_bp("cablerating_loss_bp", cablerating_loss_bp)
    return cablerating_gross_wh * cablerating_loss_bp // validation.FULL_BP


def cable_thermal_rating_days_to_threshold(
    cablerating_current_units: int, cablerating_threshold_units: int, cablerating_units_per_day: int
) -> int:
    """Days until the cable run reaches a stated threshold."""
    validation.require_non_negative("cablerating_current_units", cablerating_current_units)
    validation.require_positive_fields(
        cablerating_threshold_units=cablerating_threshold_units,
        cablerating_units_per_day=cablerating_units_per_day,
    )
    if cablerating_current_units >= cablerating_threshold_units:
        return 0
    return validation.ceil_div(
        cablerating_threshold_units - cablerating_current_units, cablerating_units_per_day
    )


def cable_thermal_rating_interval_days(
    cablerating_units_per_day: int, cablerating_allowable_units: int
) -> int:
    """Whole days the cable run stays inside an allowance."""
    validation.require_positive("cablerating_units_per_day", cablerating_units_per_day)
    validation.require_non_negative("cablerating_allowable_units", cablerating_allowable_units)
    return cablerating_allowable_units // cablerating_units_per_day


def cable_thermal_rating_cost_per_kw_cents(
    cablerating_total_cents: int, cablerating_capacity_watts: int
) -> int:
    """Cable upgrade cost per kilowatt of cable capacity, in cents."""
    validation.require_non_negative("cablerating_total_cents", cablerating_total_cents)
    validation.require_positive("cablerating_capacity_watts", cablerating_capacity_watts)
    return validation.ceil_div(cablerating_total_cents * 1000, cablerating_capacity_watts)


def cable_thermal_rating_area_capacity_watts(
    cablerating_area_m2: int, cablerating_watts_per_m2: int
) -> int:
    """Watts the cable capacity carries at a stated density."""
    validation.require_non_negative_fields(
        cablerating_area_m2=cablerating_area_m2,
        cablerating_watts_per_m2=cablerating_watts_per_m2,
    )
    return cablerating_area_m2 * cablerating_watts_per_m2


def cable_thermal_rating_share_loss_bp(
    cablerating_affected_units: int, cablerating_total_units: int, cablerating_severity_bp: int
) -> int | None:
    """Yield loss when part of the cable run fleet is affected."""
    validation.require_non_negative_fields(
        cablerating_affected_units=cablerating_affected_units,
        cablerating_total_units=cablerating_total_units,
    )
    validation.require_bp("cablerating_severity_bp", cablerating_severity_bp)
    if cablerating_affected_units > cablerating_total_units:
        raise errors.InputError(
            "bad_value", "cablerating_affected_units exceeds cablerating_total_units"
        )
    if cablerating_total_units == 0:
        return None
    return cablerating_affected_units * cablerating_severity_bp // cablerating_total_units


def cable_thermal_rating_gross_required_watts(
    cablerating_net_watts: int, cablerating_loss_bp: int
) -> int:
    """Gross watts the cable run must produce for a net target."""
    validation.require_non_negative("cablerating_net_watts", cablerating_net_watts)
    validation.require_bp("cablerating_loss_bp", cablerating_loss_bp)
    if cablerating_loss_bp >= validation.FULL_BP:
        raise errors.InputError("bad_value", "cablerating_loss_bp leaves no net output")
    return validation.ceil_div(
        cablerating_net_watts * validation.FULL_BP, validation.FULL_BP - cablerating_loss_bp
    )


def cable_thermal_rating_payback_months(
    cablerating_cost_cents: int, cablerating_monthly_saving_cents: int
) -> int:
    """Months for cable upgrade savings to repay the cable run outlay."""
    validation.require_non_negative("cablerating_cost_cents", cablerating_cost_cents)
    validation.require_positive(
        "cablerating_monthly_saving_cents", cablerating_monthly_saving_cents
    )
    return validation.ceil_div(cablerating_cost_cents, cablerating_monthly_saving_cents)
