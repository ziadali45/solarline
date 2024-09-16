"""Perovskite cell arithmetic for solar PV operations.

Money is integer cents, ratios are integer basis points
(10000 bp = 100%), power is integer watts and energy is
integer watt-hours.  Figures describe the cell string;
signed margins stay signed and unknown shares are None.
"""

from solarline import errors, validation

__all__ = [
    "perovskite_cell_area_capacity_watts",
    "perovskite_cell_cost_per_kw_cents",
    "perovskite_cell_days_to_threshold",
    "perovskite_cell_energy_after_loss_wh",
    "perovskite_cell_gross_required_watts",
    "perovskite_cell_headroom_watts",
    "perovskite_cell_interval_days",
    "perovskite_cell_loss_wh",
    "perovskite_cell_payback_months",
    "perovskite_cell_share_loss_bp",
    "perovskite_cell_units_required",
    "perovskite_cell_utilisation_bp",
]


def perovskite_cell_headroom_watts(
    perov_capacity_watts: int, perov_committed_watts: int, perov_reserve_watts: int
) -> int:
    """Spare module area after commitments and reserve for the cell string."""
    validation.require_non_negative_fields(
        perov_capacity_watts=perov_capacity_watts,
        perov_committed_watts=perov_committed_watts,
        perov_reserve_watts=perov_reserve_watts,
    )
    return perov_capacity_watts - perov_committed_watts - perov_reserve_watts


def perovskite_cell_utilisation_bp(perov_used_watts: int, perov_capacity_watts: int) -> int | None:
    """Share of module area in use by the cell string, in basis points."""
    validation.require_non_negative_fields(
        perov_used_watts=perov_used_watts,
        perov_capacity_watts=perov_capacity_watts,
    )
    return validation.ratio_bp(
        "perov_used_watts", perov_used_watts, "perov_capacity_watts", perov_capacity_watts
    )


def perovskite_cell_units_required(perov_target_watts: int, perov_unit_watts: int) -> int:
    """Whole units of cell string needed to reach a watt target."""
    validation.require_non_negative("perov_target_watts", perov_target_watts)
    validation.require_positive("perov_unit_watts", perov_unit_watts)
    return validation.ceil_div(perov_target_watts, perov_unit_watts)


def perovskite_cell_energy_after_loss_wh(perov_gross_wh: int, perov_loss_bp: int) -> int:
    """Net watt-hours from the cell string after a stated loss share."""
    validation.require_non_negative("perov_gross_wh", perov_gross_wh)
    validation.require_bp("perov_loss_bp", perov_loss_bp)
    return perov_gross_wh * (validation.FULL_BP - perov_loss_bp) // validation.FULL_BP


def perovskite_cell_loss_wh(perov_gross_wh: int, perov_loss_bp: int) -> int:
    """Watt-hours lost by the cell string at a stated loss share."""
    validation.require_non_negative("perov_gross_wh", perov_gross_wh)
    validation.require_bp("perov_loss_bp", perov_loss_bp)
    return perov_gross_wh * perov_loss_bp // validation.FULL_BP


def perovskite_cell_days_to_threshold(
    perov_current_units: int, perov_threshold_units: int, perov_units_per_day: int
) -> int:
    """Days until the cell string reaches a stated threshold."""
    validation.require_non_negative("perov_current_units", perov_current_units)
    validation.require_positive_fields(
        perov_threshold_units=perov_threshold_units,
        perov_units_per_day=perov_units_per_day,
    )
    if perov_current_units >= perov_threshold_units:
        return 0
    return validation.ceil_div(perov_threshold_units - perov_current_units, perov_units_per_day)


def perovskite_cell_interval_days(perov_units_per_day: int, perov_allowable_units: int) -> int:
    """Whole days the cell string stays inside an allowance."""
    validation.require_positive("perov_units_per_day", perov_units_per_day)
    validation.require_non_negative("perov_allowable_units", perov_allowable_units)
    return perov_allowable_units // perov_units_per_day


def perovskite_cell_cost_per_kw_cents(perov_total_cents: int, perov_capacity_watts: int) -> int:
    """Encapsulation cost per kilowatt of module area, in cents."""
    validation.require_non_negative("perov_total_cents", perov_total_cents)
    validation.require_positive("perov_capacity_watts", perov_capacity_watts)
    return validation.ceil_div(perov_total_cents * 1000, perov_capacity_watts)


def perovskite_cell_area_capacity_watts(perov_area_m2: int, perov_watts_per_m2: int) -> int:
    """Watts the module area carries at a stated density."""
    validation.require_non_negative_fields(
        perov_area_m2=perov_area_m2,
        perov_watts_per_m2=perov_watts_per_m2,
    )
    return perov_area_m2 * perov_watts_per_m2


def perovskite_cell_share_loss_bp(
    perov_affected_units: int, perov_total_units: int, perov_severity_bp: int
) -> int | None:
    """Yield loss when part of the cell string fleet is affected."""
    validation.require_non_negative_fields(
        perov_affected_units=perov_affected_units,
        perov_total_units=perov_total_units,
    )
    validation.require_bp("perov_severity_bp", perov_severity_bp)
    if perov_affected_units > perov_total_units:
        raise errors.InputError("bad_value", "perov_affected_units exceeds perov_total_units")
    if perov_total_units == 0:
        return None
    return perov_affected_units * perov_severity_bp // perov_total_units


def perovskite_cell_gross_required_watts(perov_net_watts: int, perov_loss_bp: int) -> int:
    """Gross watts the cell string must produce for a net target."""
    validation.require_non_negative("perov_net_watts", perov_net_watts)
    validation.require_bp("perov_loss_bp", perov_loss_bp)
    if perov_loss_bp >= validation.FULL_BP:
        raise errors.InputError("bad_value", "perov_loss_bp leaves no net output")
    return validation.ceil_div(
        perov_net_watts * validation.FULL_BP, validation.FULL_BP - perov_loss_bp
    )


def perovskite_cell_payback_months(perov_cost_cents: int, perov_monthly_saving_cents: int) -> int:
    """Months for encapsulation savings to repay the cell string outlay."""
    validation.require_non_negative("perov_cost_cents", perov_cost_cents)
    validation.require_positive("perov_monthly_saving_cents", perov_monthly_saving_cents)
    return validation.ceil_div(perov_cost_cents, perov_monthly_saving_cents)
