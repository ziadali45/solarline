"""Land restoration arithmetic for solar PV operations.

Money is integer cents, ratios are integer basis points
(10000 bp = 100%), power is integer watts and energy is
integer watt-hours.  Figures describe the restoration parcel;
signed margins stay signed and unknown shares are None.
"""

from solarline import errors, validation

__all__ = [
    "land_restoration_area_capacity_watts",
    "land_restoration_cost_per_kw_cents",
    "land_restoration_days_to_threshold",
    "land_restoration_energy_after_loss_wh",
    "land_restoration_gross_required_watts",
    "land_restoration_headroom_watts",
    "land_restoration_interval_days",
    "land_restoration_loss_wh",
    "land_restoration_payback_months",
    "land_restoration_share_loss_bp",
    "land_restoration_units_required",
    "land_restoration_utilisation_bp",
]


def land_restoration_headroom_watts(
    restore_capacity_watts: int, restore_committed_watts: int, restore_reserve_watts: int
) -> int:
    """Spare seeded area after commitments and reserve for the restoration parcel."""
    validation.require_non_negative_fields(
        restore_capacity_watts=restore_capacity_watts,
        restore_committed_watts=restore_committed_watts,
        restore_reserve_watts=restore_reserve_watts,
    )
    return restore_capacity_watts - restore_committed_watts - restore_reserve_watts


def land_restoration_utilisation_bp(
    restore_used_watts: int, restore_capacity_watts: int
) -> int | None:
    """Share of seeded area in use by the restoration parcel, in basis points."""
    validation.require_non_negative_fields(
        restore_used_watts=restore_used_watts,
        restore_capacity_watts=restore_capacity_watts,
    )
    return validation.ratio_bp(
        "restore_used_watts", restore_used_watts, "restore_capacity_watts", restore_capacity_watts
    )


def land_restoration_units_required(restore_target_watts: int, restore_unit_watts: int) -> int:
    """Whole units of restoration parcel needed to reach a watt target."""
    validation.require_non_negative("restore_target_watts", restore_target_watts)
    validation.require_positive("restore_unit_watts", restore_unit_watts)
    return validation.ceil_div(restore_target_watts, restore_unit_watts)


def land_restoration_energy_after_loss_wh(restore_gross_wh: int, restore_loss_bp: int) -> int:
    """Net watt-hours from the restoration parcel after a stated loss share."""
    validation.require_non_negative("restore_gross_wh", restore_gross_wh)
    validation.require_bp("restore_loss_bp", restore_loss_bp)
    return restore_gross_wh * (validation.FULL_BP - restore_loss_bp) // validation.FULL_BP


def land_restoration_loss_wh(restore_gross_wh: int, restore_loss_bp: int) -> int:
    """Watt-hours lost by the restoration parcel at a stated loss share."""
    validation.require_non_negative("restore_gross_wh", restore_gross_wh)
    validation.require_bp("restore_loss_bp", restore_loss_bp)
    return restore_gross_wh * restore_loss_bp // validation.FULL_BP


def land_restoration_days_to_threshold(
    restore_current_units: int, restore_threshold_units: int, restore_units_per_day: int
) -> int:
    """Days until the restoration parcel reaches a stated threshold."""
    validation.require_non_negative("restore_current_units", restore_current_units)
    validation.require_positive_fields(
        restore_threshold_units=restore_threshold_units,
        restore_units_per_day=restore_units_per_day,
    )
    if restore_current_units >= restore_threshold_units:
        return 0
    return validation.ceil_div(
        restore_threshold_units - restore_current_units, restore_units_per_day
    )


def land_restoration_interval_days(restore_units_per_day: int, restore_allowable_units: int) -> int:
    """Whole days the restoration parcel stays inside an allowance."""
    validation.require_positive("restore_units_per_day", restore_units_per_day)
    validation.require_non_negative("restore_allowable_units", restore_allowable_units)
    return restore_allowable_units // restore_units_per_day


def land_restoration_cost_per_kw_cents(
    restore_total_cents: int, restore_capacity_watts: int
) -> int:
    """Reseeding cost per kilowatt of seeded area, in cents."""
    validation.require_non_negative("restore_total_cents", restore_total_cents)
    validation.require_positive("restore_capacity_watts", restore_capacity_watts)
    return validation.ceil_div(restore_total_cents * 1000, restore_capacity_watts)


def land_restoration_area_capacity_watts(restore_area_m2: int, restore_watts_per_m2: int) -> int:
    """Watts the seeded area carries at a stated density."""
    validation.require_non_negative_fields(
        restore_area_m2=restore_area_m2,
        restore_watts_per_m2=restore_watts_per_m2,
    )
    return restore_area_m2 * restore_watts_per_m2


def land_restoration_share_loss_bp(
    restore_affected_units: int, restore_total_units: int, restore_severity_bp: int
) -> int | None:
    """Yield loss when part of the restoration parcel fleet is affected."""
    validation.require_non_negative_fields(
        restore_affected_units=restore_affected_units,
        restore_total_units=restore_total_units,
    )
    validation.require_bp("restore_severity_bp", restore_severity_bp)
    if restore_affected_units > restore_total_units:
        raise errors.InputError("bad_value", "restore_affected_units exceeds restore_total_units")
    if restore_total_units == 0:
        return None
    return restore_affected_units * restore_severity_bp // restore_total_units


def land_restoration_gross_required_watts(restore_net_watts: int, restore_loss_bp: int) -> int:
    """Gross watts the restoration parcel must produce for a net target."""
    validation.require_non_negative("restore_net_watts", restore_net_watts)
    validation.require_bp("restore_loss_bp", restore_loss_bp)
    if restore_loss_bp >= validation.FULL_BP:
        raise errors.InputError("bad_value", "restore_loss_bp leaves no net output")
    return validation.ceil_div(
        restore_net_watts * validation.FULL_BP, validation.FULL_BP - restore_loss_bp
    )


def land_restoration_payback_months(
    restore_cost_cents: int, restore_monthly_saving_cents: int
) -> int:
    """Months for reseeding savings to repay the restoration parcel outlay."""
    validation.require_non_negative("restore_cost_cents", restore_cost_cents)
    validation.require_positive("restore_monthly_saving_cents", restore_monthly_saving_cents)
    return validation.ceil_div(restore_cost_cents, restore_monthly_saving_cents)
