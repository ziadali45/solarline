"""Solar water heating sizing and savings, in exact integers.

Money is integer cents, rates are basis points (bp, 10_000 bp is
100%), energy is watt-hours, volumes are litres, collector area is
square decimetres (dm2, 100 dm2 is 1 m2) and temperature lift is
deci-degrees Celsius.  Division truncates toward zero except where a
size must never fall short, which rounds up.  A rate or unit cost
whose denominator is absent returns ``None``; solar energy claimed
above the load it serves is refused, never clamped.
"""

from __future__ import annotations

from solarline import validation
from solarline.errors import InputError

__all__ = [
    "annual_solar_yield_wh",
    "backup_cost_cents",
    "backup_energy_wh",
    "collector_area_dm2",
    "collector_yield_per_dm2_wh",
    "daily_hot_water_energy_wh",
    "freeze_protection_glycol_litres",
    "lifetime_net_saving_cents",
    "payback_months",
    "required_backup_power_w",
    "solar_fraction_bp",
    "specific_collector_cost_cents_per_dm2",
    "tank_volume_litres",
]


def daily_hot_water_energy_wh(litres: int, lift_deci_c: int) -> int:
    """Heat to raise a day's water: 1.163 Wh per litre per degree."""
    validation.require_non_negative("litres", litres)
    validation.require_range("lift_deci_c", lift_deci_c, 0, 900)
    return litres * lift_deci_c * 1_163 // 10_000


def collector_area_dm2(daily_energy_wh: int, irradiation_wh_per_m2: int, efficiency_bp: int) -> int:
    """Aperture that meets the daily load, rounded up to whole dm2."""
    validation.require_non_negative("daily_energy_wh", daily_energy_wh)
    validation.require_positive("irradiation_wh_per_m2", irradiation_wh_per_m2)
    validation.require_range("efficiency_bp", efficiency_bp, 1, validation.FULL_BP)
    return validation.ceil_div(daily_energy_wh * 1_000_000, irradiation_wh_per_m2 * efficiency_bp)


def tank_volume_litres(daily_litres: int, autonomy_tenths_day: int) -> int:
    """Storage for a stated autonomy in tenths of a day, never short."""
    validation.require_non_negative("daily_litres", daily_litres)
    validation.require_range("autonomy_tenths_day", autonomy_tenths_day, 0, 100)
    return validation.ceil_div(daily_litres * autonomy_tenths_day, 10)


def solar_fraction_bp(solar_wh: int, load_wh: int) -> int | None:
    """Share of the water-heating load the collectors actually carry."""
    return validation.ratio_bp("solar_wh", solar_wh, "load_wh", load_wh)


def backup_energy_wh(load_wh: int, solar_wh: int) -> int:
    """Auxiliary heat still owed after the solar contribution."""
    validation.require_non_negative("load_wh", load_wh)
    validation.require_non_negative("solar_wh", solar_wh)
    if solar_wh > load_wh:
        raise InputError("bad_value", "solar_wh must not exceed load_wh")
    return load_wh - solar_wh


def backup_cost_cents(backup_wh: int, price_cents_per_kwh: int) -> int:
    """Auxiliary energy billed per started kWh fraction, so rounded up."""
    validation.require_non_negative("backup_wh", backup_wh)
    validation.require_non_negative("price_cents_per_kwh", price_cents_per_kwh)
    return validation.ceil_div(backup_wh * price_cents_per_kwh, 1_000)


def annual_solar_yield_wh(
    area_dm2: int, irradiation_wh_per_m2_day: int, efficiency_bp: int, days: int
) -> int:
    """A year's collector harvest at one average daily irradiation."""
    validation.require_non_negative("area_dm2", area_dm2)
    validation.require_non_negative("irradiation_wh_per_m2_day", irradiation_wh_per_m2_day)
    validation.require_bp("efficiency_bp", efficiency_bp)
    validation.require_range("days", days, 0, 366)
    return area_dm2 * irradiation_wh_per_m2_day * efficiency_bp * days // 1_000_000


def collector_yield_per_dm2_wh(annual_wh: int, area_dm2: int) -> int | None:
    """Harvest density of the array; unknown for a zero-area array."""
    validation.require_non_negative("annual_wh", annual_wh)
    validation.require_non_negative("area_dm2", area_dm2)
    if area_dm2 == 0:
        return None
    return annual_wh // area_dm2


def freeze_protection_glycol_litres(loop_litres: int, glycol_bp: int) -> int:
    """Glycol to mix into the collector loop, rounded up to a litre."""
    validation.require_non_negative("loop_litres", loop_litres)
    validation.require_bp("glycol_bp", glycol_bp)
    return validation.ceil_div(loop_litres * glycol_bp, validation.FULL_BP)


def payback_months(system_cost_cents: int, monthly_saving_cents: int) -> int | None:
    """Months until savings repay the system; unknown if it saves nil."""
    validation.require_non_negative("system_cost_cents", system_cost_cents)
    validation.require_non_negative("monthly_saving_cents", monthly_saving_cents)
    if monthly_saving_cents == 0:
        return None
    return validation.ceil_div(system_cost_cents, monthly_saving_cents)


def lifetime_net_saving_cents(
    annual_saving_cents: int, annual_maintenance_cents: int, years: int
) -> int:
    """Signed lifetime saving after upkeep; a loss stays a loss."""
    validation.require_non_negative("annual_saving_cents", annual_saving_cents)
    validation.require_non_negative("annual_maintenance_cents", annual_maintenance_cents)
    validation.require_range("years", years, 0, 50)
    return (annual_saving_cents - annual_maintenance_cents) * years


def specific_collector_cost_cents_per_dm2(cost_cents: int, area_dm2: int) -> int | None:
    """Installed cost spread over aperture; unknown with no aperture."""
    validation.require_non_negative("cost_cents", cost_cents)
    validation.require_non_negative("area_dm2", area_dm2)
    if area_dm2 == 0:
        return None
    return cost_cents // area_dm2


def required_backup_power_w(backup_wh: int, heating_hours: int) -> int:
    """Element size that delivers the backup energy in the window."""
    validation.require_non_negative("backup_wh", backup_wh)
    validation.require_positive("heating_hours", heating_hours)
    return validation.ceil_div(backup_wh, heating_hours)
