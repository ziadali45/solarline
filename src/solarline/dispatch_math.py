"""Battery dispatch arithmetic in exact watt-hours and basis points.

Every flow is bounded by the tightest real constraint -- surplus,
headroom, stored energy or inverter limit -- stated as an explicit
minimum, never a silent clamp of an out-of-range input.  Negative or
physically impossible inputs (stored energy beyond capacity, a
reserve the battery cannot hold) raise ``InputError``.  Ratios whose
denominator is absent, such as autonomy with no load, return ``None``
for unknown.  Equivalent full cycles count discharged throughput
against capacity, and degradation cost spreads the purchase price
over the lifetime discharged energy the rating promises.
"""

from __future__ import annotations

from solarline.errors import InputError
from solarline.validation import require_non_negative, require_positive


def _require_bp(field: str, value: int) -> int:
    """Refuse a basis-point share outside the whole it describes."""
    if not 0 <= value <= 10000:
        raise InputError("bad_value", f"{field} must be between 0 and 10000")
    return value


def _require_stored_within_capacity(stored_wh: int, capacity_wh: int) -> None:
    """Refuse a charge level the stated battery cannot physically hold."""
    require_non_negative("stored_wh", stored_wh)
    require_positive("capacity_wh", capacity_wh)
    if stored_wh > capacity_wh:
        raise InputError("bad_value", "stored_wh exceeds capacity_wh")


def charge_from_surplus_wh(surplus_wh: int, headroom_wh: int, max_charge_wh: int) -> int:
    """Solar surplus actually absorbed, bounded by room and rate."""
    require_non_negative("surplus_wh", surplus_wh)
    require_non_negative("headroom_wh", headroom_wh)
    require_non_negative("max_charge_wh", max_charge_wh)
    return min(surplus_wh, headroom_wh, max_charge_wh)


def discharge_to_load_wh(load_wh: int, available_wh: int, max_discharge_wh: int) -> int:
    """Stored energy actually delivered, bounded by need and rate."""
    require_non_negative("load_wh", load_wh)
    require_non_negative("available_wh", available_wh)
    require_non_negative("max_discharge_wh", max_discharge_wh)
    return min(load_wh, available_wh, max_discharge_wh)


def reserve_floor_wh(capacity_wh: int, reserve_bp: int) -> int:
    """Energy held back from everyday use for outage cover."""
    require_positive("capacity_wh", capacity_wh)
    _require_bp("reserve_bp", reserve_bp)
    return capacity_wh * reserve_bp // 10000


def usable_above_reserve_wh(stored_wh: int, capacity_wh: int, reserve_bp: int) -> int:
    """Stored energy dispatch may spend without touching the reserve."""
    _require_stored_within_capacity(stored_wh, capacity_wh)
    floor = reserve_floor_wh(capacity_wh, reserve_bp)
    if stored_wh <= floor:
        return 0
    return stored_wh - floor


def peak_shaving_wh(peak_demand_w: int, target_w: int, duration_minutes: int) -> int:
    """Energy needed to hold demand at a target through a peak."""
    require_non_negative("peak_demand_w", peak_demand_w)
    require_non_negative("target_w", target_w)
    require_non_negative("duration_minutes", duration_minutes)
    if peak_demand_w <= target_w:
        return 0
    return (peak_demand_w - target_w) * duration_minutes // 60


def grid_import_after_battery_wh(load_wh: int, solar_wh: int, discharge_wh: int) -> int:
    """Grid energy still needed once solar and battery have served."""
    require_non_negative("load_wh", load_wh)
    require_non_negative("solar_wh", solar_wh)
    require_non_negative("discharge_wh", discharge_wh)
    remaining = load_wh - solar_wh - discharge_wh
    if remaining <= 0:
        return 0
    return remaining


def export_after_battery_wh(solar_wh: int, load_wh: int, charge_wh: int) -> int:
    """Solar energy left to export after load and charging are fed."""
    require_non_negative("solar_wh", solar_wh)
    require_non_negative("load_wh", load_wh)
    require_non_negative("charge_wh", charge_wh)
    remaining = solar_wh - load_wh - charge_wh
    if remaining <= 0:
        return 0
    return remaining


def equivalent_full_cycles_x100(discharge_throughput_wh: int, capacity_wh: int) -> int:
    """Lifetime wear expressed in hundredths of a full discharge."""
    require_non_negative("discharge_throughput_wh", discharge_throughput_wh)
    require_positive("capacity_wh", capacity_wh)
    return discharge_throughput_wh * 100 // capacity_wh


def degradation_cost_cents_per_kwh(
    battery_cost_cents: int, capacity_wh: int, rated_cycles: int
) -> int:
    """Purchase price spread over each rated lifetime kilowatt-hour."""
    require_non_negative("battery_cost_cents", battery_cost_cents)
    require_positive("capacity_wh", capacity_wh)
    require_positive("rated_cycles", rated_cycles)
    return battery_cost_cents * 1000 // (capacity_wh * rated_cycles)


def optimal_reserve_wh(outage_hours: int, critical_load_w: int, capacity_wh: int) -> int:
    """Reserve covering critical loads for a stated outage length."""
    require_non_negative("outage_hours", outage_hours)
    require_non_negative("critical_load_w", critical_load_w)
    require_positive("capacity_wh", capacity_wh)
    needed = outage_hours * critical_load_w
    if needed > capacity_wh:
        raise InputError("bad_value", "outage reserve exceeds capacity_wh")
    return needed


def solar_fraction_bp(solar_used_wh: int, total_load_wh: int) -> int | None:
    """Share of load met by solar; unknown when there is no load."""
    require_non_negative("solar_used_wh", solar_used_wh)
    require_non_negative("total_load_wh", total_load_wh)
    if solar_used_wh > total_load_wh:
        raise InputError("bad_value", "solar_used_wh exceeds total_load_wh")
    if total_load_wh == 0:
        return None
    return solar_used_wh * 10000 // total_load_wh


def autonomy_hours_x10(usable_wh: int, load_w: int) -> int | None:
    """Hours of cover in tenths; unknown against a zero load."""
    require_non_negative("usable_wh", usable_wh)
    require_non_negative("load_w", load_w)
    if load_w == 0:
        return None
    return usable_wh * 10 // load_w


def autonomy_with_degradation_hours_x10(
    capacity_wh: int, degradation_bp: int, reserve_bp: int, load_w: int
) -> int | None:
    """Outage cover from an aged battery keeping its reserve intact."""
    require_positive("capacity_wh", capacity_wh)
    _require_bp("degradation_bp", degradation_bp)
    _require_bp("reserve_bp", reserve_bp)
    require_non_negative("load_w", load_w)
    degraded_capacity = capacity_wh * (10000 - degradation_bp) // 10000
    usable = (
        degraded_capacity - reserve_floor_wh(degraded_capacity, reserve_bp)
        if degraded_capacity > 0
        else 0
    )
    return autonomy_hours_x10(usable, load_w)


def round_trip_loss_wh(charged_wh: int, efficiency_bp: int) -> int:
    """Energy conversion losses keep from a charge-discharge cycle."""
    require_non_negative("charged_wh", charged_wh)
    _require_bp("efficiency_bp", efficiency_bp)
    return charged_wh * (10000 - efficiency_bp) // 10000


def round_trip_output_wh(charged_wh: int, efficiency_bp: int) -> int:
    """Energy a full cycle hands back from what was put in."""
    require_non_negative("charged_wh", charged_wh)
    _require_bp("efficiency_bp", efficiency_bp)
    return charged_wh * efficiency_bp // 10000


def state_of_charge_bp(stored_wh: int, capacity_wh: int) -> int:
    """Fullness of the battery as a share of its capacity."""
    _require_stored_within_capacity(stored_wh, capacity_wh)
    return stored_wh * 10000 // capacity_wh


def headroom_wh(stored_wh: int, capacity_wh: int) -> int:
    """Room left in the battery for further charging."""
    _require_stored_within_capacity(stored_wh, capacity_wh)
    return capacity_wh - stored_wh


def time_to_full_minutes(headroom_wh_value: int, charge_power_w: int) -> int | None:
    """Minutes to fill the remaining room; unknown at zero power."""
    require_non_negative("headroom_wh", headroom_wh_value)
    require_non_negative("charge_power_w", charge_power_w)
    if charge_power_w == 0:
        return None
    return headroom_wh_value * 60 // charge_power_w
