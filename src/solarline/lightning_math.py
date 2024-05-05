"""Lightning exposure and surge-protection arithmetic, exact integers.

A ground-mounted array is a large, low, conductive structure in
open country, so lightning design starts from exposure: how big
a target the plant presents to a descending leader, how often
strikes are expected on that target, and how that expectation
compares with the risk the owner tolerates.  Only then do the
protective devices get sized -- the surge arrester's continuous
operating voltage and energy rating, and the separation distance
that keeps a struck down-conductor from flashing across to the
array frame it is meant to protect.  This module is that chain
of arithmetic; strike-location data, soil surveys and device
selection from a catalogue belong to the workflow calling it.

Units are exact integers throughout.  Lengths are millimetres,
areas are whole square metres, voltage is millivolts, current
is whole amperes, energy is joules, durations are microseconds,
and shares or factors are basis points (bp, where 10_000 bp is
100%).  Expected strike frequency is stated in micro-strikes
per year -- millionths of a strike -- because a realistic
expectation for one plant is a small fraction of a strike per
year, and whole strikes would round every real design to zero
or one.  Ground flash density is hundredths of a strike per
square kilometre per year, the precision lightning maps publish.

Exposure quantities round up: a collection area or strike
expectation understated by integer division would understate
the risk the protection is bought against.  Device ratings
round up for the same reason.  The risk index is a ratio and
floors, but it is deliberately not capped at 10_000 bp: an
index of 33_656 bp says the expectation is 3.37 times the
tolerable risk, which is the number the design conversation
needs.  Inputs outside the band a model covers are refused
with a typed ``InputError`` carrying a stable code, never
clamped: a negative height or a location factor above 100%
is a data error, and a plausible-looking answer would hide it.
"""

from __future__ import annotations

from solarline import validation
from solarline.errors import InputError

__all__ = [
    "expected_strikes_micro_per_year",
    "lightning_risk_index_bp",
    "separation_distance_mm",
    "strike_collection_area_m2",
    "surge_arrester_energy_rating_joules",
    "surge_arrester_uc_mv",
]

# pi to the precision integer arithmetic needs, as 355/113.
_PI_NUMERATOR = 355
_PI_DENOMINATOR = 113
_MM2_PER_M2 = 1_000_000
# No single array block is longer, wider or taller than this;
# beyond it the structure is several blocks, assessed separately.
_MAX_STRUCTURE_MM = 2_000_000
_MAX_HEIGHT_MM = 200_000


def strike_collection_area_m2(length_mm: int, width_mm: int, height_mm: int) -> int:
    """Ground area from which a structure collects strikes, in m2.

    The model is the standard collection-area formula for a
    rectangular structure, Ad = L*W + 6H(L+W) + 9*pi*H^2: the
    footprint itself, a border six heights wide around it, and
    the quarter-circles that border rounds into at the corners.
    Pi enters as the exact fraction 355/113 and the area rounds
    up to whole square metres, so the exposure fed into the
    strike expectation is never understated by the arithmetic.
    """
    validation.require_positive("length_mm", length_mm)
    validation.require_positive("width_mm", width_mm)
    validation.require_non_negative("height_mm", height_mm)
    validation.require_range("length_mm", length_mm, 1, _MAX_STRUCTURE_MM)
    validation.require_range("width_mm", width_mm, 1, _MAX_STRUCTURE_MM)
    validation.require_range("height_mm", height_mm, 0, _MAX_HEIGHT_MM)
    footprint_mm2 = length_mm * width_mm
    border_mm2 = 6 * height_mm * (length_mm + width_mm)
    corners_mm2 = validation.ceil_div(9 * _PI_NUMERATOR * height_mm * height_mm, _PI_DENOMINATOR)
    return validation.ceil_div(footprint_mm2 + border_mm2 + corners_mm2, _MM2_PER_M2)


def expected_strikes_micro_per_year(
    ground_flash_density_hundredths: int,
    collection_area_m2: int,
    location_factor_bp: int,
) -> int:
    """Expected strikes on the structure, in micro-strikes per year.

    The expectation is flash density times collection area,
    adjusted by a location factor in bp for surroundings: a
    plant sheltered by taller structures collects less than its
    area suggests, one on an exposed ridge the full amount.
    Density is hundredths of a strike per km2 per year and the
    result micro-strikes, so 33_656 means one strike roughly
    every thirty years.  The result rounds up, and a location
    factor above 10_000 bp -- claiming the site collects more
    than an isolated structure -- is refused.
    """
    validation.require_non_negative(
        "ground_flash_density_hundredths", ground_flash_density_hundredths
    )
    validation.require_positive("collection_area_m2", collection_area_m2)
    validation.require_positive("location_factor_bp", location_factor_bp)
    validation.require_bp("location_factor_bp", location_factor_bp)
    numerator = ground_flash_density_hundredths * collection_area_m2 * location_factor_bp
    return validation.ceil_div(numerator, 1_000_000)


def lightning_risk_index_bp(
    expected_micro_per_year: int,
    tolerable_micro_per_year: int,
) -> int:
    """Expected strike frequency as bp of the tolerable frequency.

    This is the decision number of the exposure chain: at or
    below 10_000 bp the unprotected expectation already meets
    the owner's tolerance, above it protection must close the
    gap, and the size of the index says how much closing is
    needed.  It is a ratio, not a share, so it is not capped --
    capping at 10_000 bp would report a plant at three times
    tolerable risk identically to one just at the limit.  A
    tolerable frequency of zero is refused, since no structure
    can be designed to a literally zero strike expectation.
    """
    validation.require_non_negative("expected_micro_per_year", expected_micro_per_year)
    validation.require_positive("tolerable_micro_per_year", tolerable_micro_per_year)
    return expected_micro_per_year * validation.FULL_BP // tolerable_micro_per_year


def surge_arrester_uc_mv(system_voltage_mv: int, margin_bp: int) -> int:
    """Continuous operating voltage rating an arrester needs, in mV.

    The arrester sits across the DC bus permanently, so its
    continuous operating voltage Uc must clear the highest
    voltage the bus legitimately reaches -- cold-morning open
    circuit voltage, not nameplate -- by a design margin in bp.
    Rating below that cooks the device in normal service;
    rating far above it lets surges through to the inverter.
    The rating rounds up to the next millivolt, and a margin
    above 5_000 bp is refused as a sign the system voltage
    itself was probably stated wrong.
    """
    validation.require_positive("system_voltage_mv", system_voltage_mv)
    validation.require_bp("margin_bp", margin_bp, maximum=5_000)
    return validation.ceil_div(
        system_voltage_mv * (validation.FULL_BP + margin_bp), validation.FULL_BP
    )


def surge_arrester_energy_rating_joules(
    peak_current_a: int,
    clamp_voltage_mv: int,
    duration_us: int,
) -> int:
    """Energy an arrester must absorb from one surge, in joules.

    The model is the rectangular approximation E = V * I * t:
    clamp voltage times peak discharge current times the
    impulse duration in microseconds, which for an 8/20 us
    test wave is the conservative envelope of the real pulse.
    Millivolts, amperes and microseconds combine to joules
    over a factor of a billion, and the result rounds up --
    an arrester rated a joule short is the one that fails on
    the surge it was bought for.  Durations beyond a
    millisecond are a power-frequency fault, not a surge, and
    are refused.
    """
    validation.require_positive("peak_current_a", peak_current_a)
    validation.require_positive("clamp_voltage_mv", clamp_voltage_mv)
    validation.require_range("duration_us", duration_us, 1, 1_000)
    numerator = peak_current_a * clamp_voltage_mv * duration_us
    return validation.ceil_div(numerator, 1_000_000_000)


def separation_distance_mm(
    conductor_length_mm: int,
    ki_bp: int,
    kc_bp: int,
    km_bp: int,
) -> int:
    """Air gap a down-conductor needs from nearby metalwork, in mm.

    The model is s = ki * kc / km * l: the length of conductor
    from the point considered to the nearest equipotential
    bond, scaled by a protection-level factor ki, a current
    sharing factor kc (how much of the strike this conductor
    carries), and divided by a material factor km for what
    fills the gap -- air, or masonry at half the strength.
    Each factor is stated in bp of its table value.  The gap
    rounds up, and a zero km is refused because it would claim
    the gap insulates infinitely well.
    """
    validation.require_positive("conductor_length_mm", conductor_length_mm)
    validation.require_positive("ki_bp", ki_bp)
    validation.require_bp("kc_bp", kc_bp)
    validation.require_positive("kc_bp", kc_bp)
    validation.require_positive("km_bp", km_bp)
    validation.require_bp("km_bp", km_bp)
    if ki_bp > validation.FULL_BP:
        raise InputError("bad_value", "ki_bp must not exceed 10000 bp")
    numerator = conductor_length_mm * ki_bp * kc_bp
    return validation.ceil_div(numerator, validation.FULL_BP * km_bp)
