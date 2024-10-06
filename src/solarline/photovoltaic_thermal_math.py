"""Photovoltaic-thermal panel arithmetic for solar PV operations.

Money is integer cents, ratios are integer basis points
(10000 bp = 100%), power is integer watts and energy is
integer watt-hours.  Figures describe the hybrid panel;
signed margins stay signed and unknown shares are None.
"""

from solarline import errors, validation

__all__ = [
    "photovoltaic_thermal_area_capacity_watts",
    "photovoltaic_thermal_cost_per_kw_cents",
    "photovoltaic_thermal_days_to_threshold",
    "photovoltaic_thermal_energy_after_loss_wh",
    "photovoltaic_thermal_gross_required_watts",
    "photovoltaic_thermal_headroom_watts",
    "photovoltaic_thermal_interval_days",
    "photovoltaic_thermal_loss_wh",
    "photovoltaic_thermal_payback_months",
    "photovoltaic_thermal_share_loss_bp",
    "photovoltaic_thermal_units_required",
    "photovoltaic_thermal_utilisation_bp",
]


def photovoltaic_thermal_headroom_watts(
    pvt_capacity_watts: int, pvt_committed_watts: int, pvt_reserve_watts: int
) -> int:
    """Spare absorber area after commitments and reserve for the hybrid panel."""
    validation.require_non_negative_fields(
        pvt_capacity_watts=pvt_capacity_watts,
        pvt_committed_watts=pvt_committed_watts,
        pvt_reserve_watts=pvt_reserve_watts,
    )
    return pvt_capacity_watts - pvt_committed_watts - pvt_reserve_watts


def photovoltaic_thermal_utilisation_bp(pvt_used_watts: int, pvt_capacity_watts: int) -> int | None:
    """Share of absorber area in use by the hybrid panel, in basis points."""
    validation.require_non_negative_fields(
        pvt_used_watts=pvt_used_watts,
        pvt_capacity_watts=pvt_capacity_watts,
    )
    return validation.ratio_bp(
        "pvt_used_watts", pvt_used_watts, "pvt_capacity_watts", pvt_capacity_watts
    )


def photovoltaic_thermal_units_required(pvt_target_watts: int, pvt_unit_watts: int) -> int:
    """Whole units of hybrid panel needed to reach a watt target."""
    validation.require_non_negative("pvt_target_watts", pvt_target_watts)
    validation.require_positive("pvt_unit_watts", pvt_unit_watts)
    return validation.ceil_div(pvt_target_watts, pvt_unit_watts)


def photovoltaic_thermal_energy_after_loss_wh(pvt_gross_wh: int, pvt_loss_bp: int) -> int:
    """Net watt-hours from the hybrid panel after a stated loss share."""
    validation.require_non_negative("pvt_gross_wh", pvt_gross_wh)
    validation.require_bp("pvt_loss_bp", pvt_loss_bp)
    return pvt_gross_wh * (validation.FULL_BP - pvt_loss_bp) // validation.FULL_BP


def photovoltaic_thermal_loss_wh(pvt_gross_wh: int, pvt_loss_bp: int) -> int:
    """Watt-hours lost by the hybrid panel at a stated loss share."""
    validation.require_non_negative("pvt_gross_wh", pvt_gross_wh)
    validation.require_bp("pvt_loss_bp", pvt_loss_bp)
    return pvt_gross_wh * pvt_loss_bp // validation.FULL_BP


def photovoltaic_thermal_days_to_threshold(
    pvt_current_units: int, pvt_threshold_units: int, pvt_units_per_day: int
) -> int:
    """Days until the hybrid panel reaches a stated threshold."""
    validation.require_non_negative("pvt_current_units", pvt_current_units)
    validation.require_positive_fields(
        pvt_threshold_units=pvt_threshold_units,
        pvt_units_per_day=pvt_units_per_day,
    )
    if pvt_current_units >= pvt_threshold_units:
        return 0
    return validation.ceil_div(pvt_threshold_units - pvt_current_units, pvt_units_per_day)


def photovoltaic_thermal_interval_days(pvt_units_per_day: int, pvt_allowable_units: int) -> int:
    """Whole days the hybrid panel stays inside an allowance."""
    validation.require_positive("pvt_units_per_day", pvt_units_per_day)
    validation.require_non_negative("pvt_allowable_units", pvt_allowable_units)
    return pvt_allowable_units // pvt_units_per_day


def photovoltaic_thermal_cost_per_kw_cents(pvt_total_cents: int, pvt_capacity_watts: int) -> int:
    """Plumbing cost per kilowatt of absorber area, in cents."""
    validation.require_non_negative("pvt_total_cents", pvt_total_cents)
    validation.require_positive("pvt_capacity_watts", pvt_capacity_watts)
    return validation.ceil_div(pvt_total_cents * 1000, pvt_capacity_watts)


def photovoltaic_thermal_area_capacity_watts(pvt_area_m2: int, pvt_watts_per_m2: int) -> int:
    """Watts the absorber area carries at a stated density."""
    validation.require_non_negative_fields(
        pvt_area_m2=pvt_area_m2,
        pvt_watts_per_m2=pvt_watts_per_m2,
    )
    return pvt_area_m2 * pvt_watts_per_m2


def photovoltaic_thermal_share_loss_bp(
    pvt_affected_units: int, pvt_total_units: int, pvt_severity_bp: int
) -> int | None:
    """Yield loss when part of the hybrid panel fleet is affected."""
    validation.require_non_negative_fields(
        pvt_affected_units=pvt_affected_units,
        pvt_total_units=pvt_total_units,
    )
    validation.require_bp("pvt_severity_bp", pvt_severity_bp)
    if pvt_affected_units > pvt_total_units:
        raise errors.InputError("bad_value", "pvt_affected_units exceeds pvt_total_units")
    if pvt_total_units == 0:
        return None
    return pvt_affected_units * pvt_severity_bp // pvt_total_units


def photovoltaic_thermal_gross_required_watts(pvt_net_watts: int, pvt_loss_bp: int) -> int:
    """Gross watts the hybrid panel must produce for a net target."""
    validation.require_non_negative("pvt_net_watts", pvt_net_watts)
    validation.require_bp("pvt_loss_bp", pvt_loss_bp)
    if pvt_loss_bp >= validation.FULL_BP:
        raise errors.InputError("bad_value", "pvt_loss_bp leaves no net output")
    return validation.ceil_div(pvt_net_watts * validation.FULL_BP, validation.FULL_BP - pvt_loss_bp)


def photovoltaic_thermal_payback_months(pvt_cost_cents: int, pvt_monthly_saving_cents: int) -> int:
    """Months for plumbing savings to repay the hybrid panel outlay."""
    validation.require_non_negative("pvt_cost_cents", pvt_cost_cents)
    validation.require_positive("pvt_monthly_saving_cents", pvt_monthly_saving_cents)
    return validation.ceil_div(pvt_cost_cents, pvt_monthly_saving_cents)
