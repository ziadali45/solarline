"""Lightning protection design sizing: sphere, conductors, earthing.

Lengths are integer millimetres, resistance milliohms, current
amperes, mass grams and coefficients basis points.  Division truncates
toward zero; no conductors means ``None``.  Bad geometry is refused.
"""

from __future__ import annotations

from math import isqrt

from solarline import validation
from solarline.errors import InputError

__all__ = [
    "air_terminal_height_margin_mm",
    "conductor_cross_section_mm2",
    "conductor_mass_grams",
    "down_conductor_count",
    "down_conductor_current_amps",
    "down_conductor_spacing_mm",
    "earth_electrode_count_required",
    "earth_resistance_milliohms",
    "interception_efficiency_bp",
    "mesh_width_mm",
    "parallel_earth_resistance_milliohms",
    "protected_radius_mm",
    "resistance_margin_bp",
    "rolling_sphere_radius_mm",
    "separation_distance_mm",
]

_SPHERE_RADIUS_MM = {1: 20_000, 2: 30_000, 3: 45_000, 4: 60_000}


def rolling_sphere_radius_mm(protection_level: int) -> int:
    """Sphere radius for a protection level, tightest at level one."""
    validation.require_range("protection_level", protection_level, 1, 4)
    return _SPHERE_RADIUS_MM[protection_level]


def protected_radius_mm(sphere_radius_mm: int, mast_height_mm: int) -> int:
    """Ground radius a mast shields under the rolling sphere model."""
    validation.require_positive("sphere_radius_mm", sphere_radius_mm)
    validation.require_non_negative("mast_height_mm", mast_height_mm)
    if mast_height_mm > sphere_radius_mm:
        raise InputError("bad_value", "mast_height_mm must not exceed sphere_radius_mm")
    return isqrt(2 * sphere_radius_mm * mast_height_mm - mast_height_mm**2)


def down_conductor_count(perimeter_m: int, spacing_m: int) -> int:
    """Down conductors around a perimeter at a maximum spacing."""
    validation.require_non_negative("perimeter_m", perimeter_m)
    validation.require_positive("spacing_m", spacing_m)
    return validation.ceil_div(perimeter_m, spacing_m)


def down_conductor_spacing_mm(perimeter_mm: int, conductors: int) -> int | None:
    """Actual spacing once a conductor count is fixed; unknown at none."""
    validation.require_non_negative("perimeter_mm", perimeter_mm)
    validation.require_non_negative("conductors", conductors)
    if conductors == 0:
        return None
    return perimeter_mm // conductors


def earth_resistance_milliohms(resistivity_ohm_m: int, electrode_length_mm: int) -> int:
    """Single electrode resistance, resistivity over buried length."""
    validation.require_non_negative("resistivity_ohm_m", resistivity_ohm_m)
    validation.require_positive("electrode_length_mm", electrode_length_mm)
    return resistivity_ohm_m * 1_000_000 // electrode_length_mm


def parallel_earth_resistance_milliohms(single: int, count: int) -> int | None:
    """Equal electrodes in parallel; unknown when none are installed."""
    validation.require_non_negative("single", single)
    validation.require_non_negative("count", count)
    if count == 0:
        return None
    return single // count


def earth_electrode_count_required(single: int, target: int) -> int:
    """Electrodes in parallel to reach a target resistance, rounded up."""
    validation.require_non_negative("single", single)
    validation.require_positive("target", target)
    return validation.ceil_div(single, target)


def separation_distance_mm(length_mm: int, ki_bp: int, kc_bp: int, km_bp: int) -> int:
    """Flashover separation along a conductor run, coefficients applied."""
    validation.require_non_negative("length_mm", length_mm)
    validation.require_bp("ki_bp", ki_bp)
    validation.require_bp("kc_bp", kc_bp)
    validation.require_range("km_bp", km_bp, 1, validation.FULL_BP)
    return length_mm * ki_bp * kc_bp // (km_bp * validation.FULL_BP)


def air_terminal_height_margin_mm(terminal_top_mm: int, protected_top_mm: int) -> int:
    """Signed height by which a terminal clears what it protects."""
    validation.require_non_negative("terminal_top_mm", terminal_top_mm)
    validation.require_non_negative("protected_top_mm", protected_top_mm)
    return terminal_top_mm - protected_top_mm


def down_conductor_current_amps(total_amps: int, conductors: int) -> int | None:
    """Strike current shared by one down conductor; unknown at none."""
    validation.require_non_negative("total_amps", total_amps)
    validation.require_non_negative("conductors", conductors)
    if conductors == 0:
        return None
    return total_amps // conductors


def conductor_cross_section_mm2(diameter_mm: int) -> int:
    """Round conductor section at pi over four, taken as 785 thousandths."""
    validation.require_non_negative("diameter_mm", diameter_mm)
    return 785 * diameter_mm * diameter_mm // 1_000


def conductor_mass_grams(length_mm: int, section_mm2: int, density_kg_per_m3: int) -> int:
    """Conductor mass from its volume and the metal's density."""
    validation.require_non_negative("length_mm", length_mm)
    validation.require_non_negative("section_mm2", section_mm2)
    validation.require_non_negative("density_kg_per_m3", density_kg_per_m3)
    return length_mm * section_mm2 * density_kg_per_m3 // 1_000_000


def resistance_margin_bp(target: int, actual: int) -> int | None:
    """Signed resistance headroom under target; unknown with no target."""
    validation.require_non_negative("target", target)
    validation.require_non_negative("actual", actual)
    if target == 0:
        return None
    slack = target - actual
    if slack >= 0:
        return slack * validation.FULL_BP // target
    return -((-slack) * validation.FULL_BP // target)


def mesh_width_mm(roof_length_mm: int, divisions: int) -> int | None:
    """Air-termination mesh cell width across a divided roof length."""
    validation.require_non_negative("roof_length_mm", roof_length_mm)
    validation.require_non_negative("divisions", divisions)
    if divisions == 0:
        return None
    return roof_length_mm // divisions


def interception_efficiency_bp(intercepted: int, strikes: int) -> int | None:
    """Share of strikes the system intercepted; unknown with none seen."""
    return validation.ratio_bp("intercepted", intercepted, "strikes", strikes)
