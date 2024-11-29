"""Solar tower arithmetic for solar PV operations.

Money is integer cents, ratios are integer basis points
(10000 bp = 100%), power is integer watts and energy is
integer watt-hours.  Figures describe the heliostat field;
signed margins stay signed and unknown shares are None.
"""

from solarline import errors, validation

__all__ = [
    "solar_tower_area_capacity_watts",
    "solar_tower_cost_per_kw_cents",
    "solar_tower_days_to_threshold",
    "solar_tower_energy_after_loss_wh",
    "solar_tower_gross_required_watts",
    "solar_tower_headroom_watts",
    "solar_tower_interval_days",
    "solar_tower_loss_wh",
    "solar_tower_payback_months",
    "solar_tower_share_loss_bp",
    "solar_tower_units_required",
    "solar_tower_utilisation_bp",
]


def solar_tower_headroom_watts(
    tower_capacity_watts: int, tower_committed_watts: int, tower_reserve_watts: int
) -> int:
    """Spare receiver aperture after commitments and reserve for the heliostat field."""
    validation.require_non_negative_fields(
        tower_capacity_watts=tower_capacity_watts,
        tower_committed_watts=tower_committed_watts,
        tower_reserve_watts=tower_reserve_watts,
    )
    return tower_capacity_watts - tower_committed_watts - tower_reserve_watts


def solar_tower_utilisation_bp(tower_used_watts: int, tower_capacity_watts: int) -> int | None:
    """Share of receiver aperture in use by the heliostat field, in basis points."""
    validation.require_non_negative_fields(
        tower_used_watts=tower_used_watts,
        tower_capacity_watts=tower_capacity_watts,
    )
    return validation.ratio_bp(
        "tower_used_watts", tower_used_watts, "tower_capacity_watts", tower_capacity_watts
    )


def solar_tower_units_required(tower_target_watts: int, tower_unit_watts: int) -> int:
    """Whole units of heliostat field needed to reach a watt target."""
    validation.require_non_negative("tower_target_watts", tower_target_watts)
    validation.require_positive("tower_unit_watts", tower_unit_watts)
    return validation.ceil_div(tower_target_watts, tower_unit_watts)


def solar_tower_energy_after_loss_wh(tower_gross_wh: int, tower_loss_bp: int) -> int:
    """Net watt-hours from the heliostat field after a stated loss share."""
    validation.require_non_negative("tower_gross_wh", tower_gross_wh)
    validation.require_bp("tower_loss_bp", tower_loss_bp)
    return tower_gross_wh * (validation.FULL_BP - tower_loss_bp) // validation.FULL_BP


def solar_tower_loss_wh(tower_gross_wh: int, tower_loss_bp: int) -> int:
    """Watt-hours lost by the heliostat field at a stated loss share."""
    validation.require_non_negative("tower_gross_wh", tower_gross_wh)
    validation.require_bp("tower_loss_bp", tower_loss_bp)
    return tower_gross_wh * tower_loss_bp // validation.FULL_BP


def solar_tower_days_to_threshold(
    tower_current_units: int, tower_threshold_units: int, tower_units_per_day: int
) -> int:
    """Days until the heliostat field reaches a stated threshold."""
    validation.require_non_negative("tower_current_units", tower_current_units)
    validation.require_positive_fields(
        tower_threshold_units=tower_threshold_units,
        tower_units_per_day=tower_units_per_day,
    )
    if tower_current_units >= tower_threshold_units:
        return 0
    return validation.ceil_div(tower_threshold_units - tower_current_units, tower_units_per_day)


def solar_tower_interval_days(tower_units_per_day: int, tower_allowable_units: int) -> int:
    """Whole days the heliostat field stays inside an allowance."""
    validation.require_positive("tower_units_per_day", tower_units_per_day)
    validation.require_non_negative("tower_allowable_units", tower_allowable_units)
    return tower_allowable_units // tower_units_per_day


def solar_tower_cost_per_kw_cents(tower_total_cents: int, tower_capacity_watts: int) -> int:
    """Mirror washing cost per kilowatt of receiver aperture, in cents."""
    validation.require_non_negative("tower_total_cents", tower_total_cents)
    validation.require_positive("tower_capacity_watts", tower_capacity_watts)
    return validation.ceil_div(tower_total_cents * 1000, tower_capacity_watts)


def solar_tower_area_capacity_watts(tower_area_m2: int, tower_watts_per_m2: int) -> int:
    """Watts the receiver aperture carries at a stated density."""
    validation.require_non_negative_fields(
        tower_area_m2=tower_area_m2,
        tower_watts_per_m2=tower_watts_per_m2,
    )
    return tower_area_m2 * tower_watts_per_m2


def solar_tower_share_loss_bp(
    tower_affected_units: int, tower_total_units: int, tower_severity_bp: int
) -> int | None:
    """Yield loss when part of the heliostat field fleet is affected."""
    validation.require_non_negative_fields(
        tower_affected_units=tower_affected_units,
        tower_total_units=tower_total_units,
    )
    validation.require_bp("tower_severity_bp", tower_severity_bp)
    if tower_affected_units > tower_total_units:
        raise errors.InputError("bad_value", "tower_affected_units exceeds tower_total_units")
    if tower_total_units == 0:
        return None
    return tower_affected_units * tower_severity_bp // tower_total_units


def solar_tower_gross_required_watts(tower_net_watts: int, tower_loss_bp: int) -> int:
    """Gross watts the heliostat field must produce for a net target."""
    validation.require_non_negative("tower_net_watts", tower_net_watts)
    validation.require_bp("tower_loss_bp", tower_loss_bp)
    if tower_loss_bp >= validation.FULL_BP:
        raise errors.InputError("bad_value", "tower_loss_bp leaves no net output")
    return validation.ceil_div(
        tower_net_watts * validation.FULL_BP, validation.FULL_BP - tower_loss_bp
    )


def solar_tower_payback_months(tower_cost_cents: int, tower_monthly_saving_cents: int) -> int:
    """Months for mirror washing savings to repay the heliostat field outlay."""
    validation.require_non_negative("tower_cost_cents", tower_cost_cents)
    validation.require_positive("tower_monthly_saving_cents", tower_monthly_saving_cents)
    return validation.ceil_div(tower_cost_cents, tower_monthly_saving_cents)
