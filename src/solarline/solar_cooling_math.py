"""Solar cooling loads, absorption chillers and savings arithmetic.

Energy is watt-hours, power is watts, floor and collector areas are
square decimetres (dm2), chilled-water volume is litres, money is
integer cents and a coefficient of performance (COP) is basis points
of unity, so 7_000 bp is a COP of 0.7 and 35_000 bp is 3.5.  Heat
inputs round up so a chiller is never under-fed on paper; signed
savings truncate toward zero.  A COP with no input energy, and a
solar share with no heat demand, return ``None``.
"""

from __future__ import annotations

from solarline import validation
from solarline.errors import InputError

__all__ = [
    "absorption_heat_input_wh",
    "annual_cooling_savings_cents",
    "avoided_peak_demand_w",
    "backup_heat_wh",
    "chilled_water_storage_litres",
    "chiller_capacity_tons_x100",
    "cooling_load_wh",
    "cop_bp_from_energies",
    "demand_charge_saving_cents",
    "energy_savings_cents",
    "solar_cooling_fraction_bp",
    "solar_heat_available_wh",
    "storage_discharge_hours",
]


def cooling_load_wh(area_dm2: int, load_w_per_m2: int, hours: int) -> int:
    """Sensible load of a floor plate over the occupied hours."""
    validation.require_non_negative("area_dm2", area_dm2)
    validation.require_non_negative("load_w_per_m2", load_w_per_m2)
    validation.require_range("hours", hours, 0, 24)
    return area_dm2 * load_w_per_m2 * hours // 100


def absorption_heat_input_wh(cooling_wh: int, cop_bp: int) -> int:
    """Generator heat an absorption chiller needs for its cooling.

    A COP above 2.0 is outside single/double-effect practice here,
    and a zero COP can drive nothing, so both ends are refused.
    """
    validation.require_non_negative("cooling_wh", cooling_wh)
    validation.require_range("cop_bp", cop_bp, 1, 20_000)
    return validation.ceil_div(cooling_wh * validation.FULL_BP, cop_bp)


def cop_bp_from_energies(cooling_wh: int, input_wh: int) -> int | None:
    """Measured COP in bp of unity; unknown when nothing was input."""
    validation.require_non_negative("cooling_wh", cooling_wh)
    validation.require_non_negative("input_wh", input_wh)
    if input_wh == 0:
        return None
    return cooling_wh * validation.FULL_BP // input_wh


def chilled_water_storage_litres(cooling_wh: int, swing_deci_c: int) -> int:
    """Tank volume that banks cooling across a temperature swing."""
    validation.require_non_negative("cooling_wh", cooling_wh)
    validation.require_positive("swing_deci_c", swing_deci_c)
    return validation.ceil_div(cooling_wh * 10_000, 1_163 * swing_deci_c)


def solar_heat_available_wh(area_dm2: int, irradiation_wh_per_m2: int, efficiency_bp: int) -> int:
    """Useful collector heat on offer to the chiller generator."""
    validation.require_non_negative("area_dm2", area_dm2)
    validation.require_non_negative("irradiation_wh_per_m2", irradiation_wh_per_m2)
    validation.require_bp("efficiency_bp", efficiency_bp)
    return area_dm2 * irradiation_wh_per_m2 * efficiency_bp // 1_000_000


def solar_cooling_fraction_bp(solar_heat_wh: int, heat_needed_wh: int) -> int | None:
    """Share of generator heat the collectors cover on their own."""
    return validation.ratio_bp("solar_heat_wh", solar_heat_wh, "heat_needed_wh", heat_needed_wh)


def backup_heat_wh(heat_needed_wh: int, solar_heat_wh: int) -> int:
    """Auxiliary firing still required beyond the solar heat."""
    validation.require_non_negative("heat_needed_wh", heat_needed_wh)
    validation.require_non_negative("solar_heat_wh", solar_heat_wh)
    if solar_heat_wh > heat_needed_wh:
        raise InputError("bad_value", "solar_heat_wh must not exceed heat_needed_wh")
    return heat_needed_wh - solar_heat_wh


def energy_savings_cents(baseline_wh: int, assisted_wh: int, price_cents_per_kwh: int) -> int:
    """Signed saving against the electric baseline, truncating to zero."""
    validation.require_non_negative("baseline_wh", baseline_wh)
    validation.require_non_negative("assisted_wh", assisted_wh)
    validation.require_non_negative("price_cents_per_kwh", price_cents_per_kwh)
    saved_wh = baseline_wh - assisted_wh
    if saved_wh >= 0:
        return saved_wh * price_cents_per_kwh // 1_000
    return -((-saved_wh) * price_cents_per_kwh // 1_000)


def avoided_peak_demand_w(baseline_peak_w: int, assisted_peak_w: int) -> int:
    """Signed peak shaved off the meter; negative means it grew."""
    validation.require_non_negative("baseline_peak_w", baseline_peak_w)
    validation.require_non_negative("assisted_peak_w", assisted_peak_w)
    return baseline_peak_w - assisted_peak_w


def demand_charge_saving_cents(avoided_w: int, rate_cents_per_kw_month: int, months: int) -> int:
    """Demand-charge relief from shaved peak over a billing season."""
    validation.require_non_negative("avoided_w", avoided_w)
    validation.require_non_negative("rate_cents_per_kw_month", rate_cents_per_kw_month)
    validation.require_range("months", months, 0, 12)
    return avoided_w * rate_cents_per_kw_month * months // 1_000


def annual_cooling_savings_cents(
    daily_saving_cents: int, cooling_days: int, availability_bp: int
) -> int:
    """Season saving discounted by the days the plant is available."""
    validation.require_non_negative("daily_saving_cents", daily_saving_cents)
    validation.require_range("cooling_days", cooling_days, 0, 366)
    validation.require_bp("availability_bp", availability_bp)
    return daily_saving_cents * cooling_days * availability_bp // validation.FULL_BP


def chiller_capacity_tons_x100(peak_w: int) -> int:
    """Peak cooling in hundredths of a refrigeration ton (3_517 W)."""
    validation.require_non_negative("peak_w", peak_w)
    return peak_w * 100 // 3_517


def storage_discharge_hours(storage_wh: int, load_w: int) -> int:
    """Whole hours stored cooling carries the load unaided."""
    validation.require_non_negative("storage_wh", storage_wh)
    validation.require_positive("load_w", load_w)
    return storage_wh // load_w
