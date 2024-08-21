"""Hydrogen electrolysis yield, water, storage and compression maths.

Hydrogen mass is whole grams (kilograms where the name says so),
electricity is watt-hours, water is litres, storage volume is
litres, pressure is whole bar, money is integer cents and rates are
basis points (bp).  The lower heating value used throughout is
33_330 Wh per kilogram.  Feedstock orders round up; yields
truncate.  An efficiency above 100%, or compression to a lower
pressure than the inlet, is a contradiction and is refused.
"""

from __future__ import annotations

from solarline import validation
from solarline.errors import InputError

__all__ = [
    "avoided_co2_grams",
    "compression_energy_wh",
    "deionised_water_cost_cents",
    "electrolyser_efficiency_bp",
    "fuel_cell_output_wh",
    "hydrogen_energy_wh",
    "hydrogen_grams",
    "hydrogen_kilograms",
    "hydrogen_share_of_output_bp",
    "round_trip_efficiency_bp",
    "specific_energy_wh_per_kg",
    "stack_power_w",
    "storage_volume_litres",
    "water_use_litres",
]


def hydrogen_grams(electricity_wh: int, efficiency_bp: int) -> int:
    """Grams made from electricity at an LHV efficiency in bp."""
    validation.require_non_negative("electricity_wh", electricity_wh)
    validation.require_bp("efficiency_bp", efficiency_bp)
    return electricity_wh * efficiency_bp // 333_300


def hydrogen_kilograms(electricity_wh: int, efficiency_bp: int) -> int:
    """Whole kilograms from a bulk electricity supply, truncating."""
    validation.require_non_negative("electricity_wh", electricity_wh)
    validation.require_bp("efficiency_bp", efficiency_bp)
    return electricity_wh * efficiency_bp // 333_300_000


def electrolyser_efficiency_bp(hydrogen_grams_made: int, electricity_wh: int) -> int | None:
    """LHV efficiency implied by a run; unknown with no electricity."""
    validation.require_non_negative("hydrogen_grams_made", hydrogen_grams_made)
    validation.require_non_negative("electricity_wh", electricity_wh)
    if electricity_wh == 0:
        return None
    efficiency = hydrogen_grams_made * 333_300 // electricity_wh
    if efficiency > validation.FULL_BP:
        raise InputError("bad_value", "hydrogen made exceeds electricity supplied")
    return efficiency


def water_use_litres(hydrogen_grams_made: int, purification_loss_bp: int) -> int:
    """Feed water: nine kilograms per kilogram of hydrogen, plus loss."""
    validation.require_non_negative("hydrogen_grams_made", hydrogen_grams_made)
    validation.require_bp("purification_loss_bp", purification_loss_bp)
    return validation.ceil_div(
        hydrogen_grams_made * 9 * (validation.FULL_BP + purification_loss_bp),
        1_000 * validation.FULL_BP,
    )


def hydrogen_energy_wh(hydrogen_grams_made: int) -> int:
    """Chemical energy banked in the gas at 33.33 Wh per gram."""
    validation.require_non_negative("hydrogen_grams_made", hydrogen_grams_made)
    return hydrogen_grams_made * 3_333 // 100


def fuel_cell_output_wh(hydrogen_grams_made: int, efficiency_bp: int) -> int:
    """Electricity a fuel cell returns from the stored hydrogen."""
    validation.require_non_negative("hydrogen_grams_made", hydrogen_grams_made)
    validation.require_bp("efficiency_bp", efficiency_bp)
    return hydrogen_grams_made * 3_333 * efficiency_bp // (100 * validation.FULL_BP)


def round_trip_efficiency_bp(electrolyser_bp: int, fuel_cell_bp: int) -> int:
    """Electricity-to-electricity efficiency of the whole loop."""
    validation.require_bp("electrolyser_bp", electrolyser_bp)
    validation.require_bp("fuel_cell_bp", fuel_cell_bp)
    return electrolyser_bp * fuel_cell_bp // validation.FULL_BP


def storage_volume_litres(hydrogen_grams_made: int, pressure_bar: int) -> int:
    """Tank volume at pressure, from 11_123 litres per kg at 1 bar."""
    validation.require_non_negative("hydrogen_grams_made", hydrogen_grams_made)
    validation.require_range("pressure_bar", pressure_bar, 1, 1_000)
    return validation.ceil_div(hydrogen_grams_made * 11_123, 1_000 * pressure_bar)


def compression_energy_wh(hydrogen_grams_made: int, inlet_bar: int, outlet_bar: int) -> int:
    """Compression work at 12 Wh per kg per bar of pressure rise."""
    validation.require_non_negative("hydrogen_grams_made", hydrogen_grams_made)
    validation.require_range("inlet_bar", inlet_bar, 1, 1_000)
    validation.require_range("outlet_bar", outlet_bar, 1, 1_000)
    if outlet_bar < inlet_bar:
        raise InputError("bad_value", "outlet_bar must not be below inlet_bar")
    return hydrogen_grams_made * (outlet_bar - inlet_bar) * 12 // 1_000


def specific_energy_wh_per_kg(electricity_wh: int, hydrogen_grams_made: int) -> int | None:
    """Electricity intensity per kilogram; unknown if none was made."""
    validation.require_non_negative("electricity_wh", electricity_wh)
    validation.require_non_negative("hydrogen_grams_made", hydrogen_grams_made)
    if hydrogen_grams_made == 0:
        return None
    return electricity_wh * 1_000 // hydrogen_grams_made


def stack_power_w(cells: int, cell_voltage_mv: int, current_deci_a: int) -> int:
    """Stack draw from cell count, cell millivolts and deci-amps."""
    validation.require_positive("cells", cells)
    validation.require_non_negative("cell_voltage_mv", cell_voltage_mv)
    validation.require_non_negative("current_deci_a", current_deci_a)
    return cells * cell_voltage_mv * current_deci_a // 10_000


def deionised_water_cost_cents(litres: int, price_cents_per_m3: int) -> int:
    """Purified-water bill, rounded up to whole cents owed."""
    validation.require_non_negative("litres", litres)
    validation.require_non_negative("price_cents_per_m3", price_cents_per_m3)
    return validation.ceil_div(litres * price_cents_per_m3, 1_000)


def avoided_co2_grams(hydrogen_grams_made: int, displaced_bp: int) -> int:
    """Grey-hydrogen emissions displaced, at nine kg CO2 per kg."""
    validation.require_non_negative("hydrogen_grams_made", hydrogen_grams_made)
    validation.require_bp("displaced_bp", displaced_bp)
    return hydrogen_grams_made * 9 * displaced_bp // validation.FULL_BP


def hydrogen_share_of_output_bp(hydrogen_wh: int, total_output_wh: int) -> int | None:
    """Share of plant output leaving as hydrogen rather than heat."""
    return validation.ratio_bp("hydrogen_wh", hydrogen_wh, "total_output_wh", total_output_wh)
