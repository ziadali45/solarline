"""Battery arithmetic: usable energy, cycles and round-trip losses."""

from __future__ import annotations

from solarline import validation
from solarline.errors import InputError


def usable_wh(capacity_wh: int, depth_of_discharge_bp: int) -> int:
    validation.require_positive("capacity_wh", capacity_wh)
    if not 0 <= depth_of_discharge_bp <= 10000:
        raise InputError("bad_value", "depth_of_discharge_bp out of range")
    return capacity_wh * depth_of_discharge_bp // 10000


def autonomy_hours(usable_wh_value: int, load_w: int) -> int:
    """Whole hours a usable store carries a stated load."""
    validation.require_non_negative("usable_wh", usable_wh_value)
    validation.require_positive("load_w", load_w)
    return usable_wh_value // load_w


def round_trip_wh(charged_wh: int, efficiency_bp: int) -> int:
    validation.require_non_negative("charged_wh", charged_wh)
    if not 0 <= efficiency_bp <= 10000:
        raise InputError("bad_value", "efficiency_bp out of range")
    return charged_wh * efficiency_bp // 10000


def cycles_used(throughput_wh: int, usable_wh_value: int) -> int:
    """Equivalent full cycles from lifetime throughput."""
    validation.require_non_negative("throughput_wh", throughput_wh)
    validation.require_positive("usable_wh", usable_wh_value)
    return throughput_wh // usable_wh_value


def remaining_cycles(cycle_life: int, throughput_wh: int, usable_wh_value: int) -> int:
    validation.require_positive("cycle_life", cycle_life)
    used = cycles_used(throughput_wh, usable_wh_value)
    return max(0, cycle_life - used)


def state_of_health_bp(current_capacity_wh: int, rated_capacity_wh: int) -> int:
    validation.require_non_negative("current_capacity_wh", current_capacity_wh)
    validation.require_positive("rated_capacity_wh", rated_capacity_wh)
    return current_capacity_wh * 10000 // rated_capacity_wh


def charge_time_minutes(energy_wh: int, charge_w: int) -> int:
    """Minutes to add energy at a stated rate, rounded up."""
    validation.require_non_negative("energy_wh", energy_wh)
    validation.require_positive("charge_w", charge_w)
    return -(-(energy_wh * 60) // charge_w)
