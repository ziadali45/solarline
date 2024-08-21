"""Seismic load, anchoring and inspection arithmetic in exact integers.

Lengths, gaps, embedments and slack are whole millimetres, mass is
kilograms, forces are newtons, moments are newton-metres, money is
integer cents and shares are basis points (bp, 10_000 bp is 100%,
and for acceleration 10_000 bp is one gravity).  Power elsewhere in
Solarline is watts and watt-hours; seismic figures need neither, so
none is invented.  Every result is reproducible by hand from the
stated model.  A ratio whose denominator is absent returns ``None``
-- unknown -- rather than a fabricated zero.  Margins stay signed:
an anchor short of its demand or a frame that overturns is a real
negative answer, never floored at zero.  Out-of-band readings are
refused with a typed error, never clamped into the model's span.
"""

from __future__ import annotations

from math import isqrt

from solarline import validation

# Typed refusals and shared exact-integer guards, as elsewhere.
from solarline.errors import InputError

__all__ = [
    "anchor_pullout_margin_n",
    "cable_slack_for_movement_mm",
    "combined_wind_seismic_load_n",
    "ductility_factor_bp",
    "foundation_embedment_mm",
    "inspection_priority_score_bp",
    "seismic_gap_width_mm",
    "seismic_insurance_deductible_cents",
    "seismic_load_on_racking_n",
    "soil_liquefaction_index_bp",
    "spectral_acceleration_demand_bp",
    "tilt_frame_overturning_margin_nm",
]

_GRAVITY_CENTI = 981  # 9.81 m/s^2 in hundredths, kept integral.
_MAX_ACCELERATION_BP = 30_000


def seismic_load_on_racking_n(mass_kg: int, spectral_acceleration_bp: int) -> int:
    """Horizontal inertial force the racking must resist, in newtons.

    Force is mass times acceleration; with acceleration stated in
    bp of gravity and gravity held as 981 hundredths, the product
    over a million lands in newtons with no floating point.
    """
    validation.require_non_negative("mass_kg", mass_kg)
    validation.require_bp(
        "spectral_acceleration_bp", spectral_acceleration_bp, _MAX_ACCELERATION_BP
    )
    return mass_kg * spectral_acceleration_bp * _GRAVITY_CENTI // 1_000_000


def anchor_pullout_margin_n(anchor_capacity_n: int, anchor_demand_n: int) -> int:
    """Anchor capacity beyond the seismic pullout demand, signed.

    Positive is spare grip in the foundation; negative means the
    earthquake pulls harder than the anchor holds, by exactly
    that many newtons, which the retrofit design must recover.
    """
    validation.require_non_negative("anchor_capacity_n", anchor_capacity_n)
    validation.require_non_negative("anchor_demand_n", anchor_demand_n)
    return anchor_capacity_n - anchor_demand_n


def tilt_frame_overturning_margin_nm(
    mass_kg: int, base_width_mm: int, centre_height_mm: int, acceleration_bp: int
) -> int:
    """Restoring moment less overturning moment for a tilt frame.

    Weight acting at half the base width resists tipping, while
    the inertial force at the centre height drives it; the signed
    difference in newton-metres says whether the frame stands.
    """
    validation.require_non_negative("mass_kg", mass_kg)
    validation.require_positive("base_width_mm", base_width_mm)
    validation.require_non_negative("centre_height_mm", centre_height_mm)
    validation.require_bp("acceleration_bp", acceleration_bp, _MAX_ACCELERATION_BP)
    restoring = mass_kg * _GRAVITY_CENTI * base_width_mm // 200_000
    overturning = mass_kg * acceleration_bp * _GRAVITY_CENTI * centre_height_mm
    return restoring - overturning // 1_000_000_000


def soil_liquefaction_index_bp(saturation_bp: int, loose_soil_bp: int, shaking_bp: int) -> int:
    """Liquefaction susceptibility compounding soil, water and shaking.

    Saturated loose soil under strong shaking is the dangerous
    combination, so the three shares multiply: any one of them
    near zero keeps the index low however bad the others look.
    """
    validation.require_bp("saturation_bp", saturation_bp)
    validation.require_bp("loose_soil_bp", loose_soil_bp)
    validation.require_bp("shaking_bp", shaking_bp)
    return saturation_bp * loose_soil_bp // validation.FULL_BP * shaking_bp // validation.FULL_BP


def seismic_gap_width_mm(structure_height_mm: int, drift_bp: int) -> int:
    """Clear gap two neighbouring structures need to sway apart.

    Each structure drifts by the stated share of its height, and
    the gap must absorb both movements, so the allowance doubles
    the single-structure drift rather than covering one side.
    """
    validation.require_non_negative("structure_height_mm", structure_height_mm)
    validation.require_bp("drift_bp", drift_bp)
    return 2 * structure_height_mm * drift_bp // validation.FULL_BP


def combined_wind_seismic_load_n(wind_load_n: int, seismic_load_n: int) -> int:
    """Combined lateral load by square-root-of-sum-of-squares.

    Wind and earthquake peaks are not expected in the same
    instant, so the design combination is the root of the sum of
    squares, computed exactly with integer square root.
    """
    validation.require_non_negative("wind_load_n", wind_load_n)
    validation.require_non_negative("seismic_load_n", seismic_load_n)
    return isqrt(wind_load_n * wind_load_n + seismic_load_n * seismic_load_n)


def foundation_embedment_mm(lateral_load_n: int, soil_capacity_n_per_metre: int) -> int:
    """Pile embedment depth the soil needs to carry the lateral load.

    Capacity grows with buried depth, so required depth is load
    over capacity per metre, in millimetres and rounded up: a
    pile a fraction short of the depth is a pile under capacity.
    """
    validation.require_non_negative("lateral_load_n", lateral_load_n)
    validation.require_positive("soil_capacity_n_per_metre", soil_capacity_n_per_metre)
    return validation.ceil_div(lateral_load_n * 1_000, soil_capacity_n_per_metre)


def spectral_acceleration_demand_bp(
    peak_ground_acceleration_bp: int, site_amplification_bp: int
) -> int:
    """Design spectral demand after the site soil amplifies shaking.

    Soft ground amplifies bedrock motion by the stated share, so
    demand is the peak ground acceleration scaled up by that
    share; hard rock with no amplification passes it through.
    """
    validation.require_bp(
        "peak_ground_acceleration_bp", peak_ground_acceleration_bp, _MAX_ACCELERATION_BP
    )
    validation.require_bp("site_amplification_bp", site_amplification_bp)
    scaled = peak_ground_acceleration_bp * (validation.FULL_BP + site_amplification_bp)
    return scaled // validation.FULL_BP


def ductility_factor_bp(ultimate_displacement_mm: int, yield_displacement_mm: int) -> int | None:
    """Displacement ductility: ultimate travel as a share of yield travel.

    A factor of 40_000 bp means the frame travels four times its
    yield displacement before failure; with no measured yield
    point the factor is unknown and ``None`` is returned.
    """
    validation.require_non_negative("ultimate_displacement_mm", ultimate_displacement_mm)
    validation.require_non_negative("yield_displacement_mm", yield_displacement_mm)
    if yield_displacement_mm == 0:
        return None
    if ultimate_displacement_mm < yield_displacement_mm:
        raise InputError(
            "bad_value", "ultimate_displacement_mm must not be below yield_displacement_mm"
        )
    return ultimate_displacement_mm * validation.FULL_BP // yield_displacement_mm


def inspection_priority_score_bp(damage_bp: int, criticality_bp: int) -> int:
    """Post-earthquake inspection priority from damage and criticality.

    Visible damage matters most on equipment the plant cannot run
    without, so the shares multiply: minor damage on a critical
    inverter outranks severe damage on a redundant string.
    """
    validation.require_bp("damage_bp", damage_bp)
    validation.require_bp("criticality_bp", criticality_bp)
    return damage_bp * criticality_bp // validation.FULL_BP


def cable_slack_for_movement_mm(span_mm: int, movement_bp: int) -> int:
    """Extra cable length a span needs to ride out seismic movement.

    Both ends of the span move, so slack is twice the movement
    share of the span; taut cable between two foundations is
    what tears terminations out when the ground shifts.
    """
    validation.require_non_negative("span_mm", span_mm)
    validation.require_bp("movement_bp", movement_bp)
    return 2 * span_mm * movement_bp // validation.FULL_BP


def seismic_insurance_deductible_cents(
    insured_value_cents: int, deductible_bp: int, minimum_deductible_cents: int
) -> int:
    """Earthquake deductible: percentage of value, subject to a floor.

    Percentage deductibles keep large plants carrying a real
    first loss, while the stated minimum stops small claims on
    small plants falling under the insurer's handling threshold.
    """
    validation.require_non_negative("insured_value_cents", insured_value_cents)
    validation.require_bp("deductible_bp", deductible_bp)
    validation.require_non_negative("minimum_deductible_cents", minimum_deductible_cents)
    percentage_share = insured_value_cents * deductible_bp // validation.FULL_BP
    return max(percentage_share, minimum_deductible_cents)
