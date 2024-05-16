"""Building-integrated PV facade yield, daylight and premium maths.

Areas are square decimetres (dm2, 100 dm2 is 1 m2), power is watts,
energy is watt-hours, money is integer cents, module voltage is
millivolts and rates are basis points (bp).  Signed premiums stay
signed and truncate toward zero, so a facade cheaper than the
cladding it replaces says so.  A unit premium with no capacity is
``None``; glazing claimed beyond the facade that holds it is
refused rather than scaled down to fit.
"""

from __future__ import annotations

from solarline.errors import InputError
from solarline.validation import (
    FULL_BP,
    ceil_div,
    ratio_bp,
    require_bp,
    require_non_negative,
    require_positive,
    require_range,
)

__all__ = [
    "avoided_cladding_cost_cents",
    "cost_premium_cents",
    "daylight_saving_wh",
    "effective_transmittance_bp",
    "facade_annual_yield_wh",
    "facade_capacity_w",
    "facade_string_voltage_mv",
    "facade_yield_per_dm2_wh",
    "glazing_ratio_bp",
    "net_facade_energy_wh",
    "orientation_factor_bp",
    "premium_per_watt_cents",
    "thermal_gain_wh",
]


def facade_capacity_w(area_dm2: int, module_w_per_m2: int, coverage_bp: int) -> int:
    """Nameplate watts once frames and spandrels take their share."""
    require_non_negative("area_dm2", area_dm2)
    require_non_negative("module_w_per_m2", module_w_per_m2)
    require_bp("coverage_bp", coverage_bp)
    return ceil_div(area_dm2 * module_w_per_m2 * coverage_bp, 1_000_000)


def facade_annual_yield_wh(capacity_w: int, yield_wh_per_w_year: int) -> int:
    """Yearly harvest at a stated specific yield per watt installed."""
    require_non_negative("capacity_w", capacity_w)
    require_positive("yield_wh_per_w_year", yield_wh_per_w_year)
    return capacity_w * yield_wh_per_w_year


def glazing_ratio_bp(glazed_dm2: int, facade_dm2: int) -> int | None:
    """Window-to-wall share of the elevation; unknown if no facade."""
    return ratio_bp("glazed_dm2", glazed_dm2, "facade_dm2", facade_dm2)


def daylight_saving_wh(lighting_load_wh: int, daylight_bp: int) -> int:
    """Lighting energy daylight through the glazing displaces."""
    require_non_negative("lighting_load_wh", lighting_load_wh)
    require_bp("daylight_bp", daylight_bp)
    return lighting_load_wh * daylight_bp // FULL_BP


def thermal_gain_wh(
    glazed_dm2: int, facade_dm2: int, irradiation_wh_per_m2: int, shgc_bp: int
) -> int:
    """Solar heat admitted through the glass at its heat-gain coeff."""
    require_non_negative("glazed_dm2", glazed_dm2)
    require_non_negative("facade_dm2", facade_dm2)
    require_non_negative("irradiation_wh_per_m2", irradiation_wh_per_m2)
    require_bp("shgc_bp", shgc_bp)
    if glazed_dm2 > facade_dm2:
        raise InputError("bad_value", "glazed_dm2 must not exceed facade_dm2")
    return glazed_dm2 * irradiation_wh_per_m2 * shgc_bp // 1_000_000


def effective_transmittance_bp(glazing_bp: int, frit_bp: int) -> int:
    """Light left after ceramic frit shades part of the glazing."""
    require_bp("glazing_bp", glazing_bp)
    require_bp("frit_bp", frit_bp)
    return glazing_bp * (FULL_BP - frit_bp) // FULL_BP


def avoided_cladding_cost_cents(area_dm2: int, cladding_cents_per_m2: int) -> int:
    """Conventional cladding the PV skin makes unnecessary, rounded up."""
    require_non_negative("area_dm2", area_dm2)
    require_non_negative("cladding_cents_per_m2", cladding_cents_per_m2)
    return ceil_div(area_dm2 * cladding_cents_per_m2, 100)


def cost_premium_cents(bipv_cost_cents: int, conventional_cost_cents: int) -> int:
    """Signed extra over a plain facade; negative is a saving."""
    require_non_negative("bipv_cost_cents", bipv_cost_cents)
    require_non_negative("conventional_cost_cents", conventional_cost_cents)
    return bipv_cost_cents - conventional_cost_cents


def premium_per_watt_cents(
    bipv_cost_cents: int, conventional_cost_cents: int, capacity_w: int
) -> int | None:
    """Signed premium per watt, truncating toward zero; none if no watts."""
    require_non_negative("bipv_cost_cents", bipv_cost_cents)
    require_non_negative("conventional_cost_cents", conventional_cost_cents)
    require_non_negative("capacity_w", capacity_w)
    if capacity_w == 0:
        return None
    premium = bipv_cost_cents - conventional_cost_cents
    if premium >= 0:
        return premium // capacity_w
    return -((-premium) // capacity_w)


def facade_yield_per_dm2_wh(annual_wh: int, area_dm2: int) -> int | None:
    """Harvest density of the elevation; unknown for zero area."""
    require_non_negative("annual_wh", annual_wh)
    require_non_negative("area_dm2", area_dm2)
    if area_dm2 == 0:
        return None
    return annual_wh // area_dm2


def orientation_factor_bp(azimuth_degrees_from_south: int) -> int:
    """Yield retained as the facade turns from south, 25 bp per degree."""
    require_range("azimuth_degrees_from_south", azimuth_degrees_from_south, -180, 180)
    return FULL_BP - abs(azimuth_degrees_from_south) * 25


def net_facade_energy_wh(pv_yield_wh: int, daylight_saved_wh: int, extra_cooling_wh: int) -> int:
    """Signed facade balance: generation plus daylight, less cooling."""
    require_non_negative("pv_yield_wh", pv_yield_wh)
    require_non_negative("daylight_saved_wh", daylight_saved_wh)
    require_non_negative("extra_cooling_wh", extra_cooling_wh)
    return pv_yield_wh + daylight_saved_wh - extra_cooling_wh


def facade_string_voltage_mv(
    modules_in_series: int, module_voltage_mv: int, cold_uplift_bp: int
) -> int:
    """Cold-morning string voltage, uplifted for inverter headroom."""
    require_positive("modules_in_series", modules_in_series)
    require_non_negative("module_voltage_mv", module_voltage_mv)
    require_bp("cold_uplift_bp", cold_uplift_bp)
    return modules_in_series * module_voltage_mv * (FULL_BP + cold_uplift_bp) // FULL_BP
