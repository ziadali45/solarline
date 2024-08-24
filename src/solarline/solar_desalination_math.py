"""Solar desalination output, recovery and brine arithmetic.

Volumes are whole litres, salinity is parts per million (ppm),
energy is watt-hours, membrane area is square decimetres (dm2) and
money is integer cents; rates are basis points (bp).  Sizes that
must meet a demand round up, shares truncate, and a figure whose
denominator is absent -- no feed, no product -- returns ``None``
rather than a fabricated zero.  Product or salt claimed beyond the
feed that supplied it is a contradiction and is refused.
"""

from __future__ import annotations

from solarline import validation
from solarline.errors import InputError

__all__ = [
    "annual_output_litres",
    "brine_concentration_ppm",
    "brine_volume_litres",
    "cleaning_interval_days",
    "daily_water_output_litres",
    "membrane_area_dm2",
    "membrane_count",
    "recovery_ratio_bp",
    "salt_removal_bp",
    "solar_energy_needed_wh",
    "specific_energy_wh_per_m3",
    "storage_tank_litres",
    "water_cost_cents_per_m3",
]


def daily_water_output_litres(feed_litres: int, recovery_bp: int) -> int:
    """Permeate drawn from a day's feed at the stated recovery."""
    validation.require_non_negative("feed_litres", feed_litres)
    validation.require_bp("recovery_bp", recovery_bp)
    return feed_litres * recovery_bp // validation.FULL_BP


def recovery_ratio_bp(permeate_litres: int, feed_litres: int) -> int | None:
    """Share of feed recovered as product; unknown with no feed."""
    return validation.ratio_bp("permeate_litres", permeate_litres, "feed_litres", feed_litres)


def brine_volume_litres(feed_litres: int, permeate_litres: int) -> int:
    """Concentrate left to discharge once product is taken out."""
    validation.require_non_negative("feed_litres", feed_litres)
    validation.require_non_negative("permeate_litres", permeate_litres)
    if permeate_litres > feed_litres:
        raise InputError("bad_value", "permeate_litres must not exceed feed_litres")
    return feed_litres - permeate_litres


def brine_concentration_ppm(feed_ppm: int, recovery_bp: int) -> int:
    """Salt left behind concentrates as recovery rises toward total.

    Full recovery would leave no brine to carry the salt, so a
    recovery of 10_000 bp is outside this model and refused.
    """
    validation.require_range("feed_ppm", feed_ppm, 0, 100_000)
    validation.require_range("recovery_bp", recovery_bp, 0, validation.FULL_BP - 1)
    return feed_ppm * validation.FULL_BP // (validation.FULL_BP - recovery_bp)


def specific_energy_wh_per_m3(energy_wh: int, output_litres: int) -> int | None:
    """Energy intensity of the plant; unknown when it made nothing."""
    validation.require_non_negative("energy_wh", energy_wh)
    validation.require_non_negative("output_litres", output_litres)
    if output_litres == 0:
        return None
    return energy_wh * 1_000 // output_litres


def membrane_area_dm2(output_litres: int, flux_centi_litres_per_dm2: int) -> int:
    """Membrane area for a daily output at a flux in centi-litres."""
    validation.require_non_negative("output_litres", output_litres)
    validation.require_positive("flux_centi_litres_per_dm2", flux_centi_litres_per_dm2)
    return validation.ceil_div(output_litres * 100, flux_centi_litres_per_dm2)


def membrane_count(area_dm2: int, module_area_dm2: int) -> int:
    """Whole modules to buy for the area; a part module still ships."""
    validation.require_non_negative("area_dm2", area_dm2)
    validation.require_positive("module_area_dm2", module_area_dm2)
    return validation.ceil_div(area_dm2, module_area_dm2)


def solar_energy_needed_wh(output_litres: int, specific_wh_per_m3: int) -> int:
    """Solar electricity a day's product demands at its intensity."""
    validation.require_non_negative("output_litres", output_litres)
    validation.require_non_negative("specific_wh_per_m3", specific_wh_per_m3)
    return validation.ceil_div(output_litres * specific_wh_per_m3, 1_000)


def salt_removal_bp(feed_ppm: int, permeate_ppm: int) -> int | None:
    """Share of feed salt rejected; unknown for salt-free feed."""
    validation.require_non_negative("feed_ppm", feed_ppm)
    validation.require_non_negative("permeate_ppm", permeate_ppm)
    if permeate_ppm > feed_ppm:
        raise InputError("bad_value", "permeate_ppm must not exceed feed_ppm")
    if feed_ppm == 0:
        return None
    return (feed_ppm - permeate_ppm) * validation.FULL_BP // feed_ppm


def water_cost_cents_per_m3(daily_cost_cents: int, output_litres: int) -> int | None:
    """Unit water cost, rounded up; unknown on a no-output day."""
    validation.require_non_negative("daily_cost_cents", daily_cost_cents)
    validation.require_non_negative("output_litres", output_litres)
    if output_litres == 0:
        return None
    return validation.ceil_div(daily_cost_cents * 1_000, output_litres)


def storage_tank_litres(daily_output_litres: int, autonomy_tenths_day: int, reserve_bp: int) -> int:
    """Product storage: autonomy days plus a stated reserve margin."""
    validation.require_non_negative("daily_output_litres", daily_output_litres)
    validation.require_range("autonomy_tenths_day", autonomy_tenths_day, 0, 300)
    validation.require_bp("reserve_bp", reserve_bp)
    return validation.ceil_div(
        daily_output_litres * autonomy_tenths_day * (validation.FULL_BP + reserve_bp),
        10 * validation.FULL_BP,
    )


def annual_output_litres(daily_output_litres: int, operating_days: int) -> int:
    """A year's product at one daily rate over the days it runs."""
    validation.require_non_negative("daily_output_litres", daily_output_litres)
    validation.require_range("operating_days", operating_days, 0, 366)
    return daily_output_litres * operating_days


def cleaning_interval_days(fouling_bp_per_day: int, threshold_bp: int) -> int:
    """Days until fouling reaches the cleaning threshold, rounded up."""
    validation.require_range("fouling_bp_per_day", fouling_bp_per_day, 1, validation.FULL_BP)
    validation.require_bp("threshold_bp", threshold_bp)
    return validation.ceil_div(threshold_bp, fouling_bp_per_day)
