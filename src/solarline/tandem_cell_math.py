"""Tandem cell arithmetic for solar PV operations.

Money is integer cents, ratios are integer basis points
(10000 bp = 100%), power is integer watts and energy is
integer watt-hours.  Figures describe the top cell;
signed margins stay signed and unknown shares are None.
"""

from solarline import errors, validation

__all__ = [
    "tandem_cell_area_capacity_watts",
    "tandem_cell_cost_per_kw_cents",
    "tandem_cell_days_to_threshold",
    "tandem_cell_energy_after_loss_wh",
    "tandem_cell_gross_required_watts",
    "tandem_cell_headroom_watts",
    "tandem_cell_interval_days",
    "tandem_cell_loss_wh",
    "tandem_cell_payback_months",
    "tandem_cell_share_loss_bp",
    "tandem_cell_units_required",
    "tandem_cell_utilisation_bp",
]


def tandem_cell_headroom_watts(
    tandem_capacity_watts: int, tandem_committed_watts: int, tandem_reserve_watts: int
) -> int:
    """Spare wafer area after commitments and reserve for the top cell."""
    validation.require_non_negative_fields(
        tandem_capacity_watts=tandem_capacity_watts,
        tandem_committed_watts=tandem_committed_watts,
        tandem_reserve_watts=tandem_reserve_watts,
    )
    return tandem_capacity_watts - tandem_committed_watts - tandem_reserve_watts


def tandem_cell_utilisation_bp(tandem_used_watts: int, tandem_capacity_watts: int) -> int | None:
    """Share of wafer area in use by the top cell, in basis points."""
    validation.require_non_negative_fields(
        tandem_used_watts=tandem_used_watts,
        tandem_capacity_watts=tandem_capacity_watts,
    )
    return validation.ratio_bp(
        "tandem_used_watts", tandem_used_watts, "tandem_capacity_watts", tandem_capacity_watts
    )


def tandem_cell_units_required(tandem_target_watts: int, tandem_unit_watts: int) -> int:
    """Whole units of top cell needed to reach a watt target."""
    validation.require_non_negative("tandem_target_watts", tandem_target_watts)
    validation.require_positive("tandem_unit_watts", tandem_unit_watts)
    return validation.ceil_div(tandem_target_watts, tandem_unit_watts)


def tandem_cell_energy_after_loss_wh(tandem_gross_wh: int, tandem_loss_bp: int) -> int:
    """Net watt-hours from the top cell after a stated loss share."""
    validation.require_non_negative("tandem_gross_wh", tandem_gross_wh)
    validation.require_bp("tandem_loss_bp", tandem_loss_bp)
    return tandem_gross_wh * (validation.FULL_BP - tandem_loss_bp) // validation.FULL_BP


def tandem_cell_loss_wh(tandem_gross_wh: int, tandem_loss_bp: int) -> int:
    """Watt-hours lost by the top cell at a stated loss share."""
    validation.require_non_negative("tandem_gross_wh", tandem_gross_wh)
    validation.require_bp("tandem_loss_bp", tandem_loss_bp)
    return tandem_gross_wh * tandem_loss_bp // validation.FULL_BP


def tandem_cell_days_to_threshold(
    tandem_current_units: int, tandem_threshold_units: int, tandem_units_per_day: int
) -> int:
    """Days until the top cell reaches a stated threshold."""
    validation.require_non_negative("tandem_current_units", tandem_current_units)
    validation.require_positive_fields(
        tandem_threshold_units=tandem_threshold_units,
        tandem_units_per_day=tandem_units_per_day,
    )
    if tandem_current_units >= tandem_threshold_units:
        return 0
    return validation.ceil_div(tandem_threshold_units - tandem_current_units, tandem_units_per_day)


def tandem_cell_interval_days(tandem_units_per_day: int, tandem_allowable_units: int) -> int:
    """Whole days the top cell stays inside an allowance."""
    validation.require_positive("tandem_units_per_day", tandem_units_per_day)
    validation.require_non_negative("tandem_allowable_units", tandem_allowable_units)
    return tandem_allowable_units // tandem_units_per_day


def tandem_cell_cost_per_kw_cents(tandem_total_cents: int, tandem_capacity_watts: int) -> int:
    """Bonding cost per kilowatt of wafer area, in cents."""
    validation.require_non_negative("tandem_total_cents", tandem_total_cents)
    validation.require_positive("tandem_capacity_watts", tandem_capacity_watts)
    return validation.ceil_div(tandem_total_cents * 1000, tandem_capacity_watts)


def tandem_cell_area_capacity_watts(tandem_area_m2: int, tandem_watts_per_m2: int) -> int:
    """Watts the wafer area carries at a stated density."""
    validation.require_non_negative_fields(
        tandem_area_m2=tandem_area_m2,
        tandem_watts_per_m2=tandem_watts_per_m2,
    )
    return tandem_area_m2 * tandem_watts_per_m2


def tandem_cell_share_loss_bp(
    tandem_affected_units: int, tandem_total_units: int, tandem_severity_bp: int
) -> int | None:
    """Yield loss when part of the top cell fleet is affected."""
    validation.require_non_negative_fields(
        tandem_affected_units=tandem_affected_units,
        tandem_total_units=tandem_total_units,
    )
    validation.require_bp("tandem_severity_bp", tandem_severity_bp)
    if tandem_affected_units > tandem_total_units:
        raise errors.InputError("bad_value", "tandem_affected_units exceeds tandem_total_units")
    if tandem_total_units == 0:
        return None
    return tandem_affected_units * tandem_severity_bp // tandem_total_units


def tandem_cell_gross_required_watts(tandem_net_watts: int, tandem_loss_bp: int) -> int:
    """Gross watts the top cell must produce for a net target."""
    validation.require_non_negative("tandem_net_watts", tandem_net_watts)
    validation.require_bp("tandem_loss_bp", tandem_loss_bp)
    if tandem_loss_bp >= validation.FULL_BP:
        raise errors.InputError("bad_value", "tandem_loss_bp leaves no net output")
    return validation.ceil_div(
        tandem_net_watts * validation.FULL_BP, validation.FULL_BP - tandem_loss_bp
    )


def tandem_cell_payback_months(tandem_cost_cents: int, tandem_monthly_saving_cents: int) -> int:
    """Months for bonding savings to repay the top cell outlay."""
    validation.require_non_negative("tandem_cost_cents", tandem_cost_cents)
    validation.require_positive("tandem_monthly_saving_cents", tandem_monthly_saving_cents)
    return validation.ceil_div(tandem_cost_cents, tandem_monthly_saving_cents)
