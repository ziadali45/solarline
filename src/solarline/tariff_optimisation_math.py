"""Tariff optimisation arithmetic: load shifting and peak shaving.

Money is integer cents, energy integer watt-hours, power integer
watts, prices cents per kilowatt-hour and shares basis points (bp,
10_000 bp is 100%).  An energy charge is ``wh * price // 1000`` with
the sub-cent remainder truncated toward zero.  A load-shift saving
assumes peak energy costs at least as much as off-peak; when that
premise fails the caller is told, not quietly given a negative
saving under a positive name.  Net benefits and peak headroom stay
signed where the domain is signed, ratios with an absent denominator
return ``None`` (unknown), and impossible requests -- shaving more
than the peak, shifting more than the load -- are refused with a
typed error, never clamped to what happens to be available.
"""

from __future__ import annotations

from solarline import validation
from solarline.errors import InputError

__all__ = [
    "battery_discharge_needed_wh",
    "charge_energy_needed_wh",
    "demand_charge_saving_cents",
    "flexible_load_capacity_w",
    "load_factor_bp",
    "load_factor_improvement_bp",
    "load_shift_saving_cents",
    "net_peak_shaving_benefit_cents",
    "offpeak_charging_cost_cents",
    "payback_days",
    "peak_energy_share_bp",
    "peak_reduction_needed_w",
    "shaved_peak_w",
    "shiftable_load_wh",
    "tariff_event_revenue_cents",
]


def shiftable_load_wh(total_load_wh: int, shiftable_bp: int) -> int:
    """Energy that can move out of the peak window at a stated share."""
    validation.require_non_negative("total_load_wh", total_load_wh)
    validation.require_bp("shiftable_bp", shiftable_bp)
    return total_load_wh * shiftable_bp // validation.FULL_BP


def load_shift_saving_cents(
    shifted_wh: int, peak_price_cents_per_kwh: int, offpeak_price_cents_per_kwh: int
) -> int:
    """Saving from moving energy from peak to off-peak pricing."""
    validation.require_non_negative("shifted_wh", shifted_wh)
    validation.require_non_negative("peak_price_cents_per_kwh", peak_price_cents_per_kwh)
    validation.require_non_negative("offpeak_price_cents_per_kwh", offpeak_price_cents_per_kwh)
    if offpeak_price_cents_per_kwh > peak_price_cents_per_kwh:
        raise InputError("bad_value", "off-peak price exceeds peak price; no saving premise")
    spread = peak_price_cents_per_kwh - offpeak_price_cents_per_kwh
    return shifted_wh * spread // 1000


def peak_reduction_needed_w(peak_w: int, target_peak_w: int) -> int:
    """Signed shaving needed to hit a target peak.

    Negative means the peak already sits below target and the figure
    is headroom, kept signed rather than reported as no work needed.
    """
    validation.require_non_negative("peak_w", peak_w)
    validation.require_non_negative("target_peak_w", target_peak_w)
    return peak_w - target_peak_w


def demand_charge_saving_cents(reduction_w: int, rate_cents_per_kw: int) -> int:
    """Demand charge avoided by shaving the billed peak."""
    validation.require_non_negative("reduction_w", reduction_w)
    validation.require_non_negative("rate_cents_per_kw", rate_cents_per_kw)
    return reduction_w * rate_cents_per_kw // 1000


def shaved_peak_w(peak_w: int, shaving_w: int) -> int:
    """Peak left after shaving; shaving past the peak is refused."""
    validation.require_non_negative("peak_w", peak_w)
    validation.require_non_negative("shaving_w", shaving_w)
    if shaving_w > peak_w:
        raise InputError("bad_value", "shaving_w must not exceed peak_w")
    return peak_w - shaving_w


def battery_discharge_needed_wh(peak_w: int, target_peak_w: int, duration_minutes: int) -> int:
    """Battery energy to hold demand at target through a peak window.

    A target above the peak needs no discharge, which contradicts
    asking for one, so it is refused rather than answered with zero.
    """
    validation.require_non_negative("peak_w", peak_w)
    validation.require_non_negative("target_peak_w", target_peak_w)
    validation.require_positive("duration_minutes", duration_minutes)
    if target_peak_w > peak_w:
        raise InputError("bad_value", "target_peak_w must not exceed peak_w")
    return (peak_w - target_peak_w) * duration_minutes // 60


def charge_energy_needed_wh(discharge_wh: int, efficiency_bp: int) -> int:
    """Energy to buy so a discharge survives round-trip losses.

    Rounded up: charging a watt-hour short leaves the peak unshaved,
    so the shortfall is never truncated into the plan.
    """
    validation.require_non_negative("discharge_wh", discharge_wh)
    validation.require_range("efficiency_bp", efficiency_bp, 1, validation.FULL_BP)
    return validation.ceil_div(discharge_wh * validation.FULL_BP, efficiency_bp)


def offpeak_charging_cost_cents(charge_wh: int, offpeak_price_cents_per_kwh: int) -> int:
    """What refilling the battery off-peak costs."""
    validation.require_non_negative("charge_wh", charge_wh)
    validation.require_non_negative("offpeak_price_cents_per_kwh", offpeak_price_cents_per_kwh)
    return charge_wh * offpeak_price_cents_per_kwh // 1000


def net_peak_shaving_benefit_cents(
    demand_saving_cents: int, charging_cost_cents: int, degradation_cost_cents: int
) -> int:
    """Signed benefit of a shaving cycle after its running costs.

    Negative means the cycle cost more in energy and battery wear
    than the demand charge it avoided, and says so.
    """
    validation.require_non_negative("demand_saving_cents", demand_saving_cents)
    validation.require_non_negative("charging_cost_cents", charging_cost_cents)
    validation.require_non_negative("degradation_cost_cents", degradation_cost_cents)
    return demand_saving_cents - charging_cost_cents - degradation_cost_cents


def load_factor_bp(average_load_w: int, peak_load_w: int) -> int | None:
    """Average load against peak; a flat load scores 10_000 bp."""
    return validation.ratio_bp("average_load_w", average_load_w, "peak_load_w", peak_load_w)


def load_factor_improvement_bp(before_bp: int, after_bp: int) -> int:
    """Signed load-factor change from an optimisation measure."""
    validation.require_bp("before_bp", before_bp)
    validation.require_bp("after_bp", after_bp)
    return after_bp - before_bp


def peak_energy_share_bp(peak_wh: int, total_wh: int) -> int | None:
    """Share of energy landing in the expensive peak window."""
    return validation.ratio_bp("peak_wh", peak_wh, "total_wh", total_wh)


def payback_days(implementation_cost_cents: int, daily_saving_cents: int) -> int:
    """Days for a daily saving to repay a measure, rounded up.

    A non-positive daily saving never pays back and is refused
    rather than answered with an invented horizon.
    """
    validation.require_non_negative("implementation_cost_cents", implementation_cost_cents)
    validation.require_positive("daily_saving_cents", daily_saving_cents)
    return validation.ceil_div(implementation_cost_cents, daily_saving_cents)


def flexible_load_capacity_w(devices: int, watts_per_device: int, availability_bp: int) -> int:
    """Dispatchable watts from a flexible-load fleet at availability."""
    validation.require_non_negative("devices", devices)
    validation.require_non_negative("watts_per_device", watts_per_device)
    validation.require_bp("availability_bp", availability_bp)
    return devices * watts_per_device * availability_bp // validation.FULL_BP


def tariff_event_revenue_cents(curtailed_wh: int, incentive_cents_per_kwh: int) -> int:
    """Incentive earned for curtailing load in a tariff event."""
    validation.require_non_negative("curtailed_wh", curtailed_wh)
    validation.require_non_negative("incentive_cents_per_kwh", incentive_cents_per_kwh)
    return curtailed_wh * incentive_cents_per_kwh // 1000
