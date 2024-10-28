"""Water use arithmetic for solar PV operations.

Money is integer cents, ratios are integer basis points
(10000 bp = 100%), power is integer watts and energy is
integer watt-hours.  Figures describe the washing programme;
signed margins stay signed and unknown shares are None.
"""

from solarline import errors, validation

__all__ = [
    "water_use_area_capacity_watts",
    "water_use_cost_per_kw_cents",
    "water_use_days_to_threshold",
    "water_use_energy_after_loss_wh",
    "water_use_gross_required_watts",
    "water_use_headroom_watts",
    "water_use_interval_days",
    "water_use_loss_wh",
    "water_use_payback_months",
    "water_use_share_loss_bp",
    "water_use_units_required",
    "water_use_utilisation_bp",
]


def water_use_headroom_watts(
    wateruse_capacity_watts: int, wateruse_committed_watts: int, wateruse_reserve_watts: int
) -> int:
    """Spare water budget after commitments and reserve for the washing programme."""
    validation.require_non_negative_fields(
        wateruse_capacity_watts=wateruse_capacity_watts,
        wateruse_committed_watts=wateruse_committed_watts,
        wateruse_reserve_watts=wateruse_reserve_watts,
    )
    return wateruse_capacity_watts - wateruse_committed_watts - wateruse_reserve_watts


def water_use_utilisation_bp(wateruse_used_watts: int, wateruse_capacity_watts: int) -> int | None:
    """Share of water budget in use by the washing programme, in basis points."""
    validation.require_non_negative_fields(
        wateruse_used_watts=wateruse_used_watts,
        wateruse_capacity_watts=wateruse_capacity_watts,
    )
    return validation.ratio_bp(
        "wateruse_used_watts",
        wateruse_used_watts,
        "wateruse_capacity_watts",
        wateruse_capacity_watts,
    )


def water_use_units_required(wateruse_target_watts: int, wateruse_unit_watts: int) -> int:
    """Whole units of washing programme needed to reach a watt target."""
    validation.require_non_negative("wateruse_target_watts", wateruse_target_watts)
    validation.require_positive("wateruse_unit_watts", wateruse_unit_watts)
    return validation.ceil_div(wateruse_target_watts, wateruse_unit_watts)


def water_use_energy_after_loss_wh(wateruse_gross_wh: int, wateruse_loss_bp: int) -> int:
    """Net watt-hours from the washing programme after a stated loss share."""
    validation.require_non_negative("wateruse_gross_wh", wateruse_gross_wh)
    validation.require_bp("wateruse_loss_bp", wateruse_loss_bp)
    return wateruse_gross_wh * (validation.FULL_BP - wateruse_loss_bp) // validation.FULL_BP


def water_use_loss_wh(wateruse_gross_wh: int, wateruse_loss_bp: int) -> int:
    """Watt-hours lost by the washing programme at a stated loss share."""
    validation.require_non_negative("wateruse_gross_wh", wateruse_gross_wh)
    validation.require_bp("wateruse_loss_bp", wateruse_loss_bp)
    return wateruse_gross_wh * wateruse_loss_bp // validation.FULL_BP


def water_use_days_to_threshold(
    wateruse_current_units: int, wateruse_threshold_units: int, wateruse_units_per_day: int
) -> int:
    """Days until the washing programme reaches a stated threshold."""
    validation.require_non_negative("wateruse_current_units", wateruse_current_units)
    validation.require_positive_fields(
        wateruse_threshold_units=wateruse_threshold_units,
        wateruse_units_per_day=wateruse_units_per_day,
    )
    if wateruse_current_units >= wateruse_threshold_units:
        return 0
    return validation.ceil_div(
        wateruse_threshold_units - wateruse_current_units, wateruse_units_per_day
    )


def water_use_interval_days(wateruse_units_per_day: int, wateruse_allowable_units: int) -> int:
    """Whole days the washing programme stays inside an allowance."""
    validation.require_positive("wateruse_units_per_day", wateruse_units_per_day)
    validation.require_non_negative("wateruse_allowable_units", wateruse_allowable_units)
    return wateruse_allowable_units // wateruse_units_per_day


def water_use_cost_per_kw_cents(wateruse_total_cents: int, wateruse_capacity_watts: int) -> int:
    """Water delivery cost per kilowatt of water budget, in cents."""
    validation.require_non_negative("wateruse_total_cents", wateruse_total_cents)
    validation.require_positive("wateruse_capacity_watts", wateruse_capacity_watts)
    return validation.ceil_div(wateruse_total_cents * 1000, wateruse_capacity_watts)


def water_use_area_capacity_watts(wateruse_area_m2: int, wateruse_watts_per_m2: int) -> int:
    """Watts the water budget carries at a stated density."""
    validation.require_non_negative_fields(
        wateruse_area_m2=wateruse_area_m2,
        wateruse_watts_per_m2=wateruse_watts_per_m2,
    )
    return wateruse_area_m2 * wateruse_watts_per_m2


def water_use_share_loss_bp(
    wateruse_affected_units: int, wateruse_total_units: int, wateruse_severity_bp: int
) -> int | None:
    """Yield loss when part of the washing programme fleet is affected."""
    validation.require_non_negative_fields(
        wateruse_affected_units=wateruse_affected_units,
        wateruse_total_units=wateruse_total_units,
    )
    validation.require_bp("wateruse_severity_bp", wateruse_severity_bp)
    if wateruse_affected_units > wateruse_total_units:
        raise errors.InputError("bad_value", "wateruse_affected_units exceeds wateruse_total_units")
    if wateruse_total_units == 0:
        return None
    return wateruse_affected_units * wateruse_severity_bp // wateruse_total_units


def water_use_gross_required_watts(wateruse_net_watts: int, wateruse_loss_bp: int) -> int:
    """Gross watts the washing programme must produce for a net target."""
    validation.require_non_negative("wateruse_net_watts", wateruse_net_watts)
    validation.require_bp("wateruse_loss_bp", wateruse_loss_bp)
    if wateruse_loss_bp >= validation.FULL_BP:
        raise errors.InputError("bad_value", "wateruse_loss_bp leaves no net output")
    return validation.ceil_div(
        wateruse_net_watts * validation.FULL_BP, validation.FULL_BP - wateruse_loss_bp
    )


def water_use_payback_months(wateruse_cost_cents: int, wateruse_monthly_saving_cents: int) -> int:
    """Months for water delivery savings to repay the washing programme outlay."""
    validation.require_non_negative("wateruse_cost_cents", wateruse_cost_cents)
    validation.require_positive("wateruse_monthly_saving_cents", wateruse_monthly_saving_cents)
    return validation.ceil_div(wateruse_cost_cents, wateruse_monthly_saving_cents)
