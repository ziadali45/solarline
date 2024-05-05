"""Microgrid islanding arithmetic in exact integers.

Money is integer cents, rates are integer basis points where
10000 bp is 100 percent, power is watts and energy is watt-hours.
Fuel is millilitres so generator figures stay whole. A share
whose total is absent returns None, signed headroom keeps its
sign, and out-of-range inputs are refused, never clamped,
zeroed or skipped.
"""

from __future__ import annotations

from solarline import validation
from solarline.errors import InputError

__all__ = [
    "battery_discharge_needed_w",
    "black_start_energy_wh",
    "critical_load_share_bp",
    "curtailment_needed_w",
    "fuel_runtime_minutes",
    "generation_headroom_w",
    "generator_fuel_ml",
    "island_autonomy_minutes",
    "islanding_success_bp",
    "peak_shaving_saving_cents",
    "reconnection_ramp_minutes",
    "renewable_share_bp",
    "reserve_energy_wh",
    "sheddable_load_w",
    "unserved_energy_wh",
]


def island_autonomy_minutes(usable_wh: int, critical_load_w: int) -> int:
    """Whole minutes stored energy carries the critical load alone.

    The figure floors: the final partial minute is when the
    island goes dark, so promising it would overstate autonomy
    to the customer relying on it.
    """
    validation.require_non_negative("usable_wh", usable_wh)
    validation.require_positive("critical_load_w", critical_load_w)
    return usable_wh * 60 // critical_load_w


def critical_load_share_bp(critical_w: int, total_w: int) -> int | None:
    """Share of site load classed critical and kept alive islanded.

    Critical load above total load is a classification error and
    is refused; with no total recorded the share is unknown.
    """
    return validation.ratio_bp("critical_w", critical_w, "total_w", total_w)


def sheddable_load_w(total_w: int, critical_w: int) -> int:
    """Load that can be dropped on islanding without harm.

    This is the flexibility the island controller has to work
    with. Critical load above the total contradicts the load
    schedule and is refused rather than shedding a negative.
    """
    validation.require_non_negative("total_w", total_w)
    validation.require_non_negative("critical_w", critical_w)
    if critical_w > total_w:
        raise InputError("bad_value", "critical_w must not exceed total_w")
    return total_w - critical_w


def generation_headroom_w(generation_w: int, load_w: int) -> int:
    """Generation above load inside the island, signed.

    Negative headroom is a deficit the battery or generator must
    cover before frequency sags; keeping the sign shows how far
    short the island is, not merely that it is short.
    """
    validation.require_non_negative("generation_w", generation_w)
    validation.require_non_negative("load_w", load_w)
    return generation_w - load_w


def battery_discharge_needed_w(load_w: int, generation_w: int) -> int:
    """Battery discharge power needed to balance the island.

    Only the shortfall of generation below load counts.
    Generation covering the load needs genuinely zero discharge,
    which is a balance result, not a clamp on bad input.
    """
    validation.require_non_negative("load_w", load_w)
    validation.require_non_negative("generation_w", generation_w)
    if generation_w >= load_w:
        return 0
    return load_w - generation_w


def reserve_energy_wh(critical_load_w: int, reserve_minutes: int) -> int:
    """Energy to hold in reserve for a stated islanding duration.

    The requirement rounds up: a reserve one watt-hour short of
    the promised duration fails at the end of an outage, which
    is exactly when it was meant to hold.
    """
    validation.require_non_negative("critical_load_w", critical_load_w)
    validation.require_non_negative("reserve_minutes", reserve_minutes)
    return validation.ceil_div(critical_load_w * reserve_minutes, 60)


def fuel_runtime_minutes(fuel_ml: int, consumption_ml_per_hour: int) -> int:
    """Whole minutes a generator runs on the fuel in its tank.

    Runtime floors because the engine stops part-way through
    the final minute, and refuelling plans must not assume it.
    Zero consumption is not a running generator and is refused.
    """
    validation.require_non_negative("fuel_ml", fuel_ml)
    validation.require_positive("consumption_ml_per_hour", consumption_ml_per_hour)
    return fuel_ml * 60 // consumption_ml_per_hour


def generator_fuel_ml(load_w: int, specific_ml_per_kwh: int, hours: int) -> int:
    """Fuel a generator burns carrying a load for stated hours.

    Load times hours is energy in watt-hours, priced in fuel
    per kilowatt-hour and floored once to whole millilitres.
    """
    validation.require_non_negative("load_w", load_w)
    validation.require_non_negative("specific_ml_per_kwh", specific_ml_per_kwh)
    validation.require_positive("hours", hours)
    return load_w * hours * specific_ml_per_kwh // 1000


def unserved_energy_wh(demand_wh: int, served_wh: int) -> int:
    """Energy demanded inside the island but never delivered.

    Serving more than was demanded contradicts the metering and
    is refused; the remainder is the reliability gap the next
    design iteration has to close.
    """
    validation.require_non_negative("demand_wh", demand_wh)
    validation.require_non_negative("served_wh", served_wh)
    if served_wh > demand_wh:
        raise InputError("bad_value", "served_wh must not exceed demand_wh")
    return demand_wh - served_wh


def islanding_success_bp(successful: int, attempts: int) -> int | None:
    """Share of islanding attempts that held the island up.

    More successes than attempts is a logging error and is
    refused. No attempts yet means reliability is unproven and
    returns None rather than a flattering fabricated figure.
    """
    return validation.ratio_bp("successful", successful, "attempts", attempts)


def black_start_energy_wh(load_w: int, minutes: int, efficiency_bp: int) -> int:
    """Stored energy to black-start a load through an inverter.

    The load energy divides by inverter efficiency and rounds
    up, because a black start that runs dry mid-sequence leaves
    the island dark. Zero efficiency can never start anything.
    """
    validation.require_non_negative("load_w", load_w)
    validation.require_non_negative("minutes", minutes)
    validation.require_range("efficiency_bp", efficiency_bp, 1, validation.FULL_BP)
    return validation.ceil_div(load_w * minutes * validation.FULL_BP, 60 * efficiency_bp)


def curtailment_needed_w(generation_w: int, load_w: int, battery_charge_w: int) -> int:
    """Renewable power that must be curtailed to balance the island.

    Generation first serves load, then charges the battery; only
    what neither can absorb is curtailed. Generation the island
    can absorb needs genuinely zero curtailment.
    """
    validation.require_non_negative("generation_w", generation_w)
    validation.require_non_negative("load_w", load_w)
    validation.require_non_negative("battery_charge_w", battery_charge_w)
    excess_w = generation_w - load_w - battery_charge_w
    if excess_w <= 0:
        return 0
    return excess_w


def reconnection_ramp_minutes(from_w: int, to_w: int, ramp_w_per_minute: int) -> int:
    """Minutes to ramp export back up after reconnecting to grid.

    Network operators limit how fast a reconnected microgrid may
    raise output. Ramping down is a different instruction and is
    refused here; the final partial minute counts whole.
    """
    validation.require_non_negative("from_w", from_w)
    validation.require_non_negative("to_w", to_w)
    validation.require_positive("ramp_w_per_minute", ramp_w_per_minute)
    if to_w < from_w:
        raise InputError("bad_value", "to_w must not be below from_w")
    return validation.ceil_div(to_w - from_w, ramp_w_per_minute)


def renewable_share_bp(renewable_wh: int, total_generation_wh: int) -> int | None:
    """Share of island generation that came from renewables.

    Renewable energy above total generation contradicts the
    metering; a period with no generation has no share to
    report and returns None.
    """
    return validation.ratio_bp(
        "renewable_wh", renewable_wh, "total_generation_wh", total_generation_wh
    )


def peak_shaving_saving_cents(peak_reduction_w: int, demand_charge_cents_per_kw: int) -> int:
    """Demand-charge saving from shaving the site peak, in cents.

    The charge is per kilowatt of billed peak, so the reduction
    in watts prices at a thousandth of the rate and floors to
    whole cents, as the bill it reduces would.
    """
    validation.require_non_negative("peak_reduction_w", peak_reduction_w)
    validation.require_non_negative("demand_charge_cents_per_kw", demand_charge_cents_per_kw)
    return peak_reduction_w * demand_charge_cents_per_kw // 1000
