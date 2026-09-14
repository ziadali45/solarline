"""Water use arithmetic for solar PV operations.

Money is integer cents, rates are basis points, power is watts
and energy is integer watt-hours.  Figures describe the washing programme.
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


def water_use_headroom_watts(capacity_watts: int, committed_watts: int, reserve_watts: int) -> int:
    """Spare water budget after commitments and reserve for the washing programme."""
    validation.require_non_negative_fields(
        capacity_watts=capacity_watts,
        committed_watts=committed_watts,
        reserve_watts=reserve_watts,
    )
    return capacity_watts - committed_watts - reserve_watts


def water_use_utilisation_bp(used_watts: int, capacity_watts: int) -> int | None:
    """Share of water budget in use by the washing programme, in basis points."""
    validation.require_non_negative_fields(
        used_watts=used_watts,
        capacity_watts=capacity_watts,
    )
    return validation.ratio_bp(
        "used_watts",
        used_watts,
        "capacity_watts",
        capacity_watts,
    )


def water_use_units_required(target_watts: int, unit_watts: int) -> int:
    """Whole units of washing programme needed to reach a watt target."""
    validation.require_non_negative("target_watts", target_watts)
    validation.require_positive("unit_watts", unit_watts)
    return validation.ceil_div(target_watts, unit_watts)


def water_use_energy_after_loss_wh(gross_wh: int, loss_bp: int) -> int:
    """Net watt-hours from the washing programme after a stated loss share."""
    validation.require_non_negative("gross_wh", gross_wh)
    validation.require_bp("loss_bp", loss_bp)
    return gross_wh * (validation.FULL_BP - loss_bp) // validation.FULL_BP


def water_use_loss_wh(gross_wh: int, loss_bp: int) -> int:
    """Watt-hours lost by the washing programme at a stated loss share."""
    validation.require_non_negative("gross_wh", gross_wh)
    validation.require_bp("loss_bp", loss_bp)
    return gross_wh * loss_bp // validation.FULL_BP


def water_use_days_to_threshold(
    current_units: int, threshold_units: int, units_per_day: int
) -> int:
    """Days until the washing programme reaches a stated threshold."""
    validation.require_non_negative("current_units", current_units)
    validation.require_positive_fields(
        threshold_units=threshold_units,
        units_per_day=units_per_day,
    )
    if current_units >= threshold_units:
        return 0
    return validation.ceil_div(threshold_units - current_units, units_per_day)


def water_use_interval_days(units_per_day: int, allowable_units: int) -> int:
    """Whole days the washing programme stays inside an allowance."""
    validation.require_positive("units_per_day", units_per_day)
    validation.require_non_negative("allowable_units", allowable_units)
    return allowable_units // units_per_day


def water_use_cost_per_kw_cents(total_cents: int, capacity_watts: int) -> int:
    """Water delivery cost per kilowatt of water budget, in cents."""
    validation.require_non_negative("total_cents", total_cents)
    validation.require_positive("capacity_watts", capacity_watts)
    return validation.ceil_div(total_cents * 1000, capacity_watts)


def water_use_area_capacity_watts(area_m2: int, watts_per_m2: int) -> int:
    """Watts the water budget carries at a stated density."""
    validation.require_non_negative_fields(
        area_m2=area_m2,
        watts_per_m2=watts_per_m2,
    )
    return area_m2 * watts_per_m2


def water_use_share_loss_bp(affected_units: int, total_units: int, severity_bp: int) -> int | None:
    """Yield loss when part of the washing programme fleet is affected."""
    validation.require_non_negative_fields(
        affected_units=affected_units,
        total_units=total_units,
    )
    validation.require_bp("severity_bp", severity_bp)
    if affected_units > total_units:
        raise errors.InputError("bad_value", "affected_units exceeds total_units")
    if total_units == 0:
        return None
    return affected_units * severity_bp // total_units


def water_use_gross_required_watts(net_watts: int, loss_bp: int) -> int:
    """Gross watts the washing programme must produce for a net target."""
    validation.require_non_negative("net_watts", net_watts)
    validation.require_bp("loss_bp", loss_bp)
    if loss_bp >= validation.FULL_BP:
        raise errors.InputError("bad_value", "loss_bp leaves no net output")
    return validation.ceil_div(net_watts * validation.FULL_BP, validation.FULL_BP - loss_bp)


def water_use_payback_months(cost_cents: int, monthly_saving_cents: int) -> int:
    """Months for water delivery savings to repay the washing programme outlay."""
    validation.require_non_negative("cost_cents", cost_cents)
    validation.require_positive("monthly_saving_cents", monthly_saving_cents)
    return validation.ceil_div(cost_cents, monthly_saving_cents)
