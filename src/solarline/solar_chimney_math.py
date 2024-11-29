"""Solar chimney arithmetic for solar PV operations.

Money is integer cents, ratios are integer basis points
(10000 bp = 100%), power is integer watts and energy is
integer watt-hours.  Figures describe the collector canopy;
signed margins stay signed and unknown shares are None.
"""

from solarline import errors, validation

__all__ = [
    "solar_chimney_area_capacity_watts",
    "solar_chimney_cost_per_kw_cents",
    "solar_chimney_days_to_threshold",
    "solar_chimney_energy_after_loss_wh",
    "solar_chimney_gross_required_watts",
    "solar_chimney_headroom_watts",
    "solar_chimney_interval_days",
    "solar_chimney_loss_wh",
    "solar_chimney_payback_months",
    "solar_chimney_share_loss_bp",
    "solar_chimney_units_required",
    "solar_chimney_utilisation_bp",
]


def solar_chimney_headroom_watts(
    chimney_capacity_watts: int, chimney_committed_watts: int, chimney_reserve_watts: int
) -> int:
    """Spare canopy area after commitments and reserve for the collector canopy."""
    validation.require_non_negative_fields(
        chimney_capacity_watts=chimney_capacity_watts,
        chimney_committed_watts=chimney_committed_watts,
        chimney_reserve_watts=chimney_reserve_watts,
    )
    return chimney_capacity_watts - chimney_committed_watts - chimney_reserve_watts


def solar_chimney_utilisation_bp(
    chimney_used_watts: int, chimney_capacity_watts: int
) -> int | None:
    """Share of canopy area in use by the collector canopy, in basis points."""
    validation.require_non_negative_fields(
        chimney_used_watts=chimney_used_watts,
        chimney_capacity_watts=chimney_capacity_watts,
    )
    return validation.ratio_bp(
        "chimney_used_watts", chimney_used_watts, "chimney_capacity_watts", chimney_capacity_watts
    )


def solar_chimney_units_required(chimney_target_watts: int, chimney_unit_watts: int) -> int:
    """Whole units of collector canopy needed to reach a watt target."""
    validation.require_non_negative("chimney_target_watts", chimney_target_watts)
    validation.require_positive("chimney_unit_watts", chimney_unit_watts)
    return validation.ceil_div(chimney_target_watts, chimney_unit_watts)


def solar_chimney_energy_after_loss_wh(chimney_gross_wh: int, chimney_loss_bp: int) -> int:
    """Net watt-hours from the collector canopy after a stated loss share."""
    validation.require_non_negative("chimney_gross_wh", chimney_gross_wh)
    validation.require_bp("chimney_loss_bp", chimney_loss_bp)
    return chimney_gross_wh * (validation.FULL_BP - chimney_loss_bp) // validation.FULL_BP


def solar_chimney_loss_wh(chimney_gross_wh: int, chimney_loss_bp: int) -> int:
    """Watt-hours lost by the collector canopy at a stated loss share."""
    validation.require_non_negative("chimney_gross_wh", chimney_gross_wh)
    validation.require_bp("chimney_loss_bp", chimney_loss_bp)
    return chimney_gross_wh * chimney_loss_bp // validation.FULL_BP


def solar_chimney_days_to_threshold(
    chimney_current_units: int, chimney_threshold_units: int, chimney_units_per_day: int
) -> int:
    """Days until the collector canopy reaches a stated threshold."""
    validation.require_non_negative("chimney_current_units", chimney_current_units)
    validation.require_positive_fields(
        chimney_threshold_units=chimney_threshold_units,
        chimney_units_per_day=chimney_units_per_day,
    )
    if chimney_current_units >= chimney_threshold_units:
        return 0
    return validation.ceil_div(
        chimney_threshold_units - chimney_current_units, chimney_units_per_day
    )


def solar_chimney_interval_days(chimney_units_per_day: int, chimney_allowable_units: int) -> int:
    """Whole days the collector canopy stays inside an allowance."""
    validation.require_positive("chimney_units_per_day", chimney_units_per_day)
    validation.require_non_negative("chimney_allowable_units", chimney_allowable_units)
    return chimney_allowable_units // chimney_units_per_day


def solar_chimney_cost_per_kw_cents(chimney_total_cents: int, chimney_capacity_watts: int) -> int:
    """Turbine overhaul cost per kilowatt of canopy area, in cents."""
    validation.require_non_negative("chimney_total_cents", chimney_total_cents)
    validation.require_positive("chimney_capacity_watts", chimney_capacity_watts)
    return validation.ceil_div(chimney_total_cents * 1000, chimney_capacity_watts)


def solar_chimney_area_capacity_watts(chimney_area_m2: int, chimney_watts_per_m2: int) -> int:
    """Watts the canopy area carries at a stated density."""
    validation.require_non_negative_fields(
        chimney_area_m2=chimney_area_m2,
        chimney_watts_per_m2=chimney_watts_per_m2,
    )
    return chimney_area_m2 * chimney_watts_per_m2


def solar_chimney_share_loss_bp(
    chimney_affected_units: int, chimney_total_units: int, chimney_severity_bp: int
) -> int | None:
    """Yield loss when part of the collector canopy fleet is affected."""
    validation.require_non_negative_fields(
        chimney_affected_units=chimney_affected_units,
        chimney_total_units=chimney_total_units,
    )
    validation.require_bp("chimney_severity_bp", chimney_severity_bp)
    if chimney_affected_units > chimney_total_units:
        raise errors.InputError("bad_value", "chimney_affected_units exceeds chimney_total_units")
    if chimney_total_units == 0:
        return None
    return chimney_affected_units * chimney_severity_bp // chimney_total_units


def solar_chimney_gross_required_watts(chimney_net_watts: int, chimney_loss_bp: int) -> int:
    """Gross watts the collector canopy must produce for a net target."""
    validation.require_non_negative("chimney_net_watts", chimney_net_watts)
    validation.require_bp("chimney_loss_bp", chimney_loss_bp)
    if chimney_loss_bp >= validation.FULL_BP:
        raise errors.InputError("bad_value", "chimney_loss_bp leaves no net output")
    return validation.ceil_div(
        chimney_net_watts * validation.FULL_BP, validation.FULL_BP - chimney_loss_bp
    )


def solar_chimney_payback_months(chimney_cost_cents: int, chimney_monthly_saving_cents: int) -> int:
    """Months for turbine overhaul savings to repay the collector canopy outlay."""
    validation.require_non_negative("chimney_cost_cents", chimney_cost_cents)
    validation.require_positive("chimney_monthly_saving_cents", chimney_monthly_saving_cents)
    return validation.ceil_div(chimney_cost_cents, chimney_monthly_saving_cents)
