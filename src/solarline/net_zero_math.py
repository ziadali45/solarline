"""Net-zero building energy balance arithmetic.

Energy is integer watt-hours (Wh), power is watts (W), floor area is whole
square metres and ratios are integer basis points (bp, where ``FULL_BP`` is
100%). All arithmetic is exact integer arithmetic; where a division cannot be
exact the rounding direction is stated in the function docstring. Capacity and
generation needed to reach a target round up, because rounding down would
state a target met that is not; shares floor or truncate toward zero, so an
offset is never overstated. A ratio whose denominator is absent returns
``None`` -- unknown -- rather than a fabricated zero. Balances stay signed:
a building exporting more than it consumes is net positive, and that surplus
is a real answer, not an error to clamp away. Offset may exceed 100%.
"""

from __future__ import annotations

from solarline import validation

__all__ = [
    "annual_consumption_wh",
    "battery_capacity_for_surplus_wh",
    "deficit_wh",
    "energy_use_intensity_wh_per_m2",
    "export_share_of_generation_bp",
    "grid_import_share_bp",
    "net_energy_balance_wh",
    "net_zero_gap_bp",
    "offset_fraction_bp",
    "peak_net_demand_w",
    "renewable_fraction_bp",
    "required_additional_generation_wh",
    "required_capacity_w",
    "seasonal_balance_wh",
    "self_sufficiency_bp",
    "surplus_wh",
]


def _signed_share_bp(difference: int, denominator: int) -> int:
    """Signed share in bp, truncated toward zero so sign is never inflated."""
    if difference >= 0:
        return difference * validation.FULL_BP // denominator
    return -((-difference) * validation.FULL_BP // denominator)


def net_energy_balance_wh(consumption_wh: int, generation_wh: int) -> int:
    """Signed balance: positive is a deficit owed, negative is surplus."""
    validation.require_non_negative("consumption_wh", consumption_wh)
    validation.require_non_negative("generation_wh", generation_wh)
    return consumption_wh - generation_wh


def offset_fraction_bp(generation_wh: int, consumption_wh: int) -> int | None:
    """Generation as a share of consumption, in bp; may exceed 100%.

    Floors so the offset claimed never exceeds the offset achieved, and is
    unknown when nothing was consumed.
    """
    validation.require_non_negative("generation_wh", generation_wh)
    validation.require_non_negative("consumption_wh", consumption_wh)
    if consumption_wh == 0:
        return None
    return generation_wh * validation.FULL_BP // consumption_wh


def surplus_wh(generation_wh: int, consumption_wh: int) -> int:
    """Generation beyond consumption; zero when there is none."""
    validation.require_non_negative("generation_wh", generation_wh)
    validation.require_non_negative("consumption_wh", consumption_wh)
    return max(generation_wh - consumption_wh, 0)


def deficit_wh(consumption_wh: int, generation_wh: int) -> int:
    """Consumption beyond generation; zero when fully offset."""
    validation.require_non_negative("consumption_wh", consumption_wh)
    validation.require_non_negative("generation_wh", generation_wh)
    return max(consumption_wh - generation_wh, 0)


def required_additional_generation_wh(
    consumption_wh: int, generation_wh: int, target_offset_bp: int
) -> int:
    """Extra generation needed to reach a target offset share.

    The generation the target demands rounds up, so meeting the stated
    figure truly meets the target; zero when already there.
    """
    validation.require_non_negative("consumption_wh", consumption_wh)
    validation.require_non_negative("generation_wh", generation_wh)
    validation.require_bp("target_offset_bp", target_offset_bp)
    needed_wh = validation.ceil_div(consumption_wh * target_offset_bp, validation.FULL_BP)
    return max(needed_wh - generation_wh, 0)


def required_capacity_w(additional_wh: int, specific_yield_wh_per_w: int) -> int:
    """Capacity whose expected yield covers the additional energy.

    Rounds up: a part watt of shortfall still needs a watt installed. A
    zero yield is refused, since no capacity could ever close the gap.
    """
    validation.require_non_negative("additional_wh", additional_wh)
    validation.require_positive("specific_yield_wh_per_w", specific_yield_wh_per_w)
    return validation.ceil_div(additional_wh, specific_yield_wh_per_w)


def annual_consumption_wh(daily_wh: int, days: int) -> int:
    """Consumption over a stated number of days, at most a leap year."""
    validation.require_non_negative("daily_wh", daily_wh)
    validation.require_range("days", days, 1, 366)
    return daily_wh * days


def energy_use_intensity_wh_per_m2(annual_wh: int, floor_area_m2: int) -> int | None:
    """Annual energy per square metre, floored; unknown without an area."""
    validation.require_non_negative("annual_wh", annual_wh)
    validation.require_non_negative("floor_area_m2", floor_area_m2)
    if floor_area_m2 == 0:
        return None
    return annual_wh // floor_area_m2


def self_sufficiency_bp(self_consumed_wh: int, consumption_wh: int) -> int | None:
    """Share of consumption met on site; unknown if nothing was consumed."""
    return validation.ratio_bp(
        "self_consumed_wh", self_consumed_wh, "consumption_wh", consumption_wh
    )


def grid_import_share_bp(import_wh: int, consumption_wh: int) -> int | None:
    """Share of consumption imported from the grid, in bp."""
    return validation.ratio_bp("import_wh", import_wh, "consumption_wh", consumption_wh)


def export_share_of_generation_bp(export_wh: int, generation_wh: int) -> int | None:
    """Share of generation exported rather than used on site, in bp."""
    return validation.ratio_bp("export_wh", export_wh, "generation_wh", generation_wh)


def net_zero_gap_bp(generation_wh: int, consumption_wh: int) -> int | None:
    """Distance to net zero in bp: positive short, negative beyond it.

    Unknown when nothing was consumed; truncated toward zero either way.
    """
    validation.require_non_negative("generation_wh", generation_wh)
    validation.require_non_negative("consumption_wh", consumption_wh)
    if consumption_wh == 0:
        return None
    return _signed_share_bp(consumption_wh - generation_wh, consumption_wh)


def renewable_fraction_bp(renewable_wh: int, total_wh: int) -> int | None:
    """Renewable share of all energy used, in bp; unknown if none used."""
    return validation.ratio_bp("renewable_wh", renewable_wh, "total_wh", total_wh)


def peak_net_demand_w(peak_load_w: int, coincident_generation_w: int) -> int:
    """Peak draw net of generation at that moment; negative is export."""
    validation.require_non_negative("peak_load_w", peak_load_w)
    validation.require_non_negative("coincident_generation_w", coincident_generation_w)
    return peak_load_w - coincident_generation_w


def battery_capacity_for_surplus_wh(surplus_energy_wh: int, capture_bp: int) -> int:
    """Storage capacity to capture a share of surplus generation.

    Rounds up, so the stated capacity truly holds the share intended.
    """
    validation.require_non_negative("surplus_energy_wh", surplus_energy_wh)
    validation.require_bp("capture_bp", capture_bp)
    return validation.ceil_div(surplus_energy_wh * capture_bp, validation.FULL_BP)


def seasonal_balance_wh(summer_surplus_wh: int, winter_deficit_wh: int) -> int:
    """Signed year balance across seasons; negative means still short."""
    validation.require_non_negative("summer_surplus_wh", summer_surplus_wh)
    validation.require_non_negative("winter_deficit_wh", winter_deficit_wh)
    return summer_surplus_wh - winter_deficit_wh
