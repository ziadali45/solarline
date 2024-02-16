"""Earthing and fault-conductor arithmetic in exact integer units.

A solar plant's earthing system has to do three jobs at once: hold
the earth electrode resistance low enough that a fault raises the
array frames by a survivable amount, carry the fault current for
the time the protection takes to clear it without the conductor
itself failing, and keep the voltage a person can touch across
their body inside the limit the design adopts.  This module is
the arithmetic behind those three checks, and nothing else: soil
surveys, protection coordination and installation practice belong
to the engineering workflow that calls it.

Units are exact integers throughout, so a result can be stored,
compared and re-derived without float drift.  Resistance is
milliohms, voltage is millivolts, current is whole amperes,
lengths are millimetres, conductor cross-section is hundredths
of a square millimetre (so 7_000 means 70.00 mm2, a standard
size that whole mm2 could not state exactly at smaller sizes),
mass is grams, soil resistivity is ohm-metres, and shares are
basis points (bp, where 10_000 bp is 100%).

Two rounding rules run through the module.  Safety quantities --
resistance, required cross-section, touch voltage -- round up,
so integer division never understates the hazard or the copper
needed to meet it.  Quantities that describe what is physically
there, such as conductor mass, also round up, because a part
gram still has to be bought, carried and clamped.  Inputs
outside the band a model covers are refused with a typed
``InputError`` carrying a stable code, never clamped into range:
a rod length of zero or a soil resistivity beyond any surveyed
soil is a data error, and reporting a plausible-looking number
for it would hide exactly the mistake the check exists to catch.
"""

from __future__ import annotations

from math import isqrt

from solarline import validation
from solarline.errors import InputError

__all__ = [
    "conductor_mass_grams",
    "earth_electrode_resistance_milliohms",
    "next_standard_conductor_mm2",
    "parallel_electrodes_resistance_milliohms",
    "required_conductor_area_mm2_hundredths",
    "touch_voltage_mv",
]

# Standard annealed-copper earthing sizes, whole mm2, ascending.
_STANDARD_SIZES_MM2 = (16, 25, 35, 50, 70, 95, 120, 150, 185, 240, 300)
# Surveyed soils run from wet clay to dry rock; beyond this the
# single-rod model stops describing anything a contractor drives.
_MAX_SOIL_RESISTIVITY_OHM_M = 10_000
_MIN_ROD_LENGTH_MM = 500
_MAX_ROD_LENGTH_MM = 30_000
_MIN_ROD_DIAMETER_MM = 8
_MAX_ROD_DIAMETER_MM = 100


def earth_electrode_resistance_milliohms(
    soil_resistivity_ohm_m: int,
    rod_length_mm: int,
    rod_diameter_mm: int,
) -> int:
    """Resistance of one driven earth rod, in milliohms.

    The model is the rational approximation R = rho / (2 * L),
    with the rod's diameter credited as extra effective length
    at five times its value, which keeps the weak logarithmic
    diameter effect without leaving integer arithmetic.  A
    100 ohm-metre soil and a 3 m rod therefore land near
    16 ohms, the right neighbourhood for a single rod, and the
    result rounds up so the design never assumes a better
    electrode than the soil offers.
    """
    validation.require_positive("soil_resistivity_ohm_m", soil_resistivity_ohm_m)
    validation.require_range(
        "soil_resistivity_ohm_m", soil_resistivity_ohm_m, 1, _MAX_SOIL_RESISTIVITY_OHM_M
    )
    validation.require_range("rod_length_mm", rod_length_mm, _MIN_ROD_LENGTH_MM, _MAX_ROD_LENGTH_MM)
    validation.require_range(
        "rod_diameter_mm", rod_diameter_mm, _MIN_ROD_DIAMETER_MM, _MAX_ROD_DIAMETER_MM
    )
    effective_length_mm = rod_length_mm + 5 * rod_diameter_mm
    return validation.ceil_div(soil_resistivity_ohm_m * 500_000, effective_length_mm)


def parallel_electrodes_resistance_milliohms(
    single_electrode_milliohms: int,
    electrode_count: int,
    utilisation_bp: int,
) -> int:
    """Combined resistance of identical rods bonded in parallel.

    Rods driven close together share soil, so each added rod
    contributes less than its nameplate conductance; the
    utilisation factor states that discount in bp (8_000 bp is
    a typical allowance for rods spaced about a rod-length
    apart).  The combined resistance is the single-rod value
    divided by the effective rod count, rounded up.  A
    utilisation above 10_000 bp would claim the group beats
    ideal parallel resistors, so it is refused.
    """
    validation.require_positive("single_electrode_milliohms", single_electrode_milliohms)
    validation.require_positive("electrode_count", electrode_count)
    validation.require_positive("utilisation_bp", utilisation_bp)
    validation.require_bp("utilisation_bp", utilisation_bp)
    effective = electrode_count * utilisation_bp
    return validation.ceil_div(single_electrode_milliohms * validation.FULL_BP, effective)


def required_conductor_area_mm2_hundredths(
    fault_current_a: int,
    clearing_time_ms: int,
    material_constant: int,
) -> int:
    """Adiabatic minimum conductor area for a fault, in 0.01 mm2.

    The adiabatic relation S = I * sqrt(t) / k sizes a conductor
    that must absorb the fault energy as heat before protection
    clears: ``material_constant`` is k in A*sqrt(s)/mm2 (143 for
    copper, 94 for aluminium, 52 for steel in common tables).
    The square root is taken with ``isqrt`` at a fixed scale so
    the result stays exact integer arithmetic, and the area
    rounds up because a conductor a fraction short is short.
    Clearing times beyond ten seconds are not a protection
    clearing time at all, so they are refused.
    """
    validation.require_positive("fault_current_a", fault_current_a)
    validation.require_range("clearing_time_ms", clearing_time_ms, 1, 10_000)
    validation.require_positive("material_constant", material_constant)
    # hundredths of mm2 = I * sqrt(clearing_ms * 10) / k, scaled.
    scaled_root = isqrt(clearing_time_ms * 10_000_000)
    return validation.ceil_div(fault_current_a * scaled_root, material_constant * 1_000)


def next_standard_conductor_mm2(required_area_mm2_hundredths: int) -> int:
    """Smallest standard conductor size covering a required area.

    Conductors are bought in standard sizes, so the adiabatic
    minimum is stepped up to the next stocked size in whole
    mm2; a requirement landing exactly on a size takes that
    size, not the one above.  A requirement beyond the largest
    standard size is refused rather than silently capped,
    because the answer then is parallel runs or a busbar, which
    is a design decision the caller must make explicitly.
    """
    validation.require_positive("required_area_mm2_hundredths", required_area_mm2_hundredths)
    for size_mm2 in _STANDARD_SIZES_MM2:
        if required_area_mm2_hundredths <= size_mm2 * 100:
            return size_mm2
    raise InputError(
        "bad_value",
        "required_area_mm2_hundredths exceeds the largest standard conductor",
    )


def touch_voltage_mv(
    fault_current_a: int,
    earth_resistance_milliohms: int,
    touch_fraction_bp: int,
) -> int:
    """Voltage a person can touch during a fault, in millivolts.

    The full earth potential rise is fault current times earth
    resistance; equipotential bonding means a person bridging
    frame and soil only sees a fraction of that rise, stated in
    bp.  Amperes times milliohms is already millivolts, so the
    product needs no scaling, only the fraction applied and the
    result rounded up: understating a touch voltage by integer
    division would flatter the safety case.  A fraction above
    10_000 bp claims the person sees more than the whole rise
    and is refused.
    """
    validation.require_non_negative("fault_current_a", fault_current_a)
    validation.require_positive("earth_resistance_milliohms", earth_resistance_milliohms)
    validation.require_bp("touch_fraction_bp", touch_fraction_bp)
    rise_mv = fault_current_a * earth_resistance_milliohms
    return validation.ceil_div(rise_mv * touch_fraction_bp, validation.FULL_BP)


def conductor_mass_grams(
    length_mm: int,
    area_mm2_hundredths: int,
    density_g_per_cm3_hundredths: int,
) -> int:
    """Mass of a conductor run, in grams, from geometry and density.

    Volume is length times cross-section; density is stated in
    hundredths of a gram per cubic centimetre (896 for copper,
    270 for aluminium) so the whole computation stays integral.
    The result rounds up to the next gram: cable is ordered,
    transported and supported by the mass actually present, and
    a part gram rounded away across a long run of parallel
    conductors becomes a real shortfall in the order.
    """
    validation.require_positive("length_mm", length_mm)
    validation.require_positive("area_mm2_hundredths", area_mm2_hundredths)
    validation.require_positive("density_g_per_cm3_hundredths", density_g_per_cm3_hundredths)
    numerator = length_mm * area_mm2_hundredths * density_g_per_cm3_hundredths
    return validation.ceil_div(numerator, 10_000_000)
