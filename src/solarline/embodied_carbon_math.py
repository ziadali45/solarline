"""Embodied carbon arithmetic for solar PV operations.

Money is integer cents, ratios are integer basis points
(10000 bp = 100%), power is integer watts and energy is
integer watt-hours.  Figures describe the module batch;
signed margins stay signed and unknown shares are None.
"""

from solarline import errors, validation

__all__ = [
    "embodied_carbon_area_capacity_watts",
    "embodied_carbon_cost_per_kw_cents",
    "embodied_carbon_days_to_threshold",
    "embodied_carbon_energy_after_loss_wh",
    "embodied_carbon_gross_required_watts",
    "embodied_carbon_headroom_watts",
    "embodied_carbon_interval_days",
    "embodied_carbon_loss_wh",
    "embodied_carbon_payback_months",
    "embodied_carbon_share_loss_bp",
    "embodied_carbon_units_required",
    "embodied_carbon_utilisation_bp",
]


def embodied_carbon_headroom_watts(
    embodied_capacity_watts: int, embodied_committed_watts: int, embodied_reserve_watts: int
) -> int:
    """Spare installed capacity after commitments and reserve for the module batch."""
    validation.require_non_negative_fields(
        embodied_capacity_watts=embodied_capacity_watts,
        embodied_committed_watts=embodied_committed_watts,
        embodied_reserve_watts=embodied_reserve_watts,
    )
    return embodied_capacity_watts - embodied_committed_watts - embodied_reserve_watts


def embodied_carbon_utilisation_bp(
    embodied_used_watts: int, embodied_capacity_watts: int
) -> int | None:
    """Share of installed capacity in use by the module batch, in basis points."""
    validation.require_non_negative_fields(
        embodied_used_watts=embodied_used_watts,
        embodied_capacity_watts=embodied_capacity_watts,
    )
    return validation.ratio_bp(
        "embodied_used_watts",
        embodied_used_watts,
        "embodied_capacity_watts",
        embodied_capacity_watts,
    )


def embodied_carbon_units_required(embodied_target_watts: int, embodied_unit_watts: int) -> int:
    """Whole units of module batch needed to reach a watt target."""
    validation.require_non_negative("embodied_target_watts", embodied_target_watts)
    validation.require_positive("embodied_unit_watts", embodied_unit_watts)
    return validation.ceil_div(embodied_target_watts, embodied_unit_watts)


def embodied_carbon_energy_after_loss_wh(embodied_gross_wh: int, embodied_loss_bp: int) -> int:
    """Net watt-hours from the module batch after a stated loss share."""
    validation.require_non_negative("embodied_gross_wh", embodied_gross_wh)
    validation.require_bp("embodied_loss_bp", embodied_loss_bp)
    return embodied_gross_wh * (validation.FULL_BP - embodied_loss_bp) // validation.FULL_BP


def embodied_carbon_loss_wh(embodied_gross_wh: int, embodied_loss_bp: int) -> int:
    """Watt-hours lost by the module batch at a stated loss share."""
    validation.require_non_negative("embodied_gross_wh", embodied_gross_wh)
    validation.require_bp("embodied_loss_bp", embodied_loss_bp)
    return embodied_gross_wh * embodied_loss_bp // validation.FULL_BP


def embodied_carbon_days_to_threshold(
    embodied_current_units: int, embodied_threshold_units: int, embodied_units_per_day: int
) -> int:
    """Days until the module batch reaches a stated threshold."""
    validation.require_non_negative("embodied_current_units", embodied_current_units)
    validation.require_positive_fields(
        embodied_threshold_units=embodied_threshold_units,
        embodied_units_per_day=embodied_units_per_day,
    )
    if embodied_current_units >= embodied_threshold_units:
        return 0
    return validation.ceil_div(
        embodied_threshold_units - embodied_current_units, embodied_units_per_day
    )


def embodied_carbon_interval_days(
    embodied_units_per_day: int, embodied_allowable_units: int
) -> int:
    """Whole days the module batch stays inside an allowance."""
    validation.require_positive("embodied_units_per_day", embodied_units_per_day)
    validation.require_non_negative("embodied_allowable_units", embodied_allowable_units)
    return embodied_allowable_units // embodied_units_per_day


def embodied_carbon_cost_per_kw_cents(
    embodied_total_cents: int, embodied_capacity_watts: int
) -> int:
    """Carbon offset cost per kilowatt of installed capacity, in cents."""
    validation.require_non_negative("embodied_total_cents", embodied_total_cents)
    validation.require_positive("embodied_capacity_watts", embodied_capacity_watts)
    return validation.ceil_div(embodied_total_cents * 1000, embodied_capacity_watts)


def embodied_carbon_area_capacity_watts(embodied_area_m2: int, embodied_watts_per_m2: int) -> int:
    """Watts the installed capacity carries at a stated density."""
    validation.require_non_negative_fields(
        embodied_area_m2=embodied_area_m2,
        embodied_watts_per_m2=embodied_watts_per_m2,
    )
    return embodied_area_m2 * embodied_watts_per_m2


def embodied_carbon_share_loss_bp(
    embodied_affected_units: int, embodied_total_units: int, embodied_severity_bp: int
) -> int | None:
    """Yield loss when part of the module batch fleet is affected."""
    validation.require_non_negative_fields(
        embodied_affected_units=embodied_affected_units,
        embodied_total_units=embodied_total_units,
    )
    validation.require_bp("embodied_severity_bp", embodied_severity_bp)
    if embodied_affected_units > embodied_total_units:
        raise errors.InputError("bad_value", "embodied_affected_units exceeds embodied_total_units")
    if embodied_total_units == 0:
        return None
    return embodied_affected_units * embodied_severity_bp // embodied_total_units


def embodied_carbon_gross_required_watts(embodied_net_watts: int, embodied_loss_bp: int) -> int:
    """Gross watts the module batch must produce for a net target."""
    validation.require_non_negative("embodied_net_watts", embodied_net_watts)
    validation.require_bp("embodied_loss_bp", embodied_loss_bp)
    if embodied_loss_bp >= validation.FULL_BP:
        raise errors.InputError("bad_value", "embodied_loss_bp leaves no net output")
    return validation.ceil_div(
        embodied_net_watts * validation.FULL_BP, validation.FULL_BP - embodied_loss_bp
    )


def embodied_carbon_payback_months(
    embodied_cost_cents: int, embodied_monthly_saving_cents: int
) -> int:
    """Months for carbon offset savings to repay the module batch outlay."""
    validation.require_non_negative("embodied_cost_cents", embodied_cost_cents)
    validation.require_positive("embodied_monthly_saving_cents", embodied_monthly_saving_cents)
    return validation.ceil_div(embodied_cost_cents, embodied_monthly_saving_cents)
