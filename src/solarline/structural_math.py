"""Structural arithmetic for module mounting and roof loading.

Forces are integer newtons, masses integer kilograms, areas are
stated in tenths of a square metre and shares in basis points where
10000 bp is the whole. Gravity uses 981 hundredths of a metre per
second squared, so one kilogram weighs 981/100 newtons in every
conversion here. Margins keep their sign; a missing denominator
yields None instead of a fabricated ratio.
"""

from __future__ import annotations

from solarline import errors, validation


def _require_factor_bp(field: str, value: int) -> int:
    """A load factor may exceed unity but not twice the stated load."""
    validation.require_non_negative(field, value)
    if value > 20000:
        raise errors.InputError(f"factor_over_20000_{field}", f"{field} must not exceed 20000 bp")
    return value


def wind_load_n(area_m2_x10: int, pressure_pa: int) -> int:
    """Wind force on an area under a stated pressure in pascals.

    Area is tenths of a square metre, so the product of area and
    pressure is divided by ten to land in whole newtons, floored.
    """
    validation.require_non_negative("area_m2_x10", area_m2_x10)
    validation.require_non_negative("pressure_pa", pressure_pa)
    return area_m2_x10 * pressure_pa // 10


def snow_load_n(area_m2_x10: int, snow_pa: int, slope_bp: int) -> int:
    """Snow force reduced by the roof-slope retention factor.

    The slope factor is the share of flat-roof snow load the pitched
    surface retains, in basis points; a flat roof passes 10000.
    """
    validation.require_non_negative("area_m2_x10", area_m2_x10)
    validation.require_non_negative("snow_pa", snow_pa)
    validation.require_non_negative("slope_bp", slope_bp)
    if slope_bp > 10000:
        raise errors.InputError("bp_over_10000_slope_bp", "slope_bp must not exceed 10000 bp")
    return area_m2_x10 * snow_pa * slope_bp // (10 * 10000)


def ballast_kg_needed(uplift_n: int, existing_dead_n: int, safety_factor_bp: int) -> int:
    """Ballast mass so dead load resists uplift with the safety factor.

    Required resisting force is uplift scaled by the factor, less the
    dead load already present; the shortfall converts to kilograms
    rounding up, and no shortfall means no ballast at all.
    """
    validation.require_non_negative("uplift_n", uplift_n)
    validation.require_non_negative("existing_dead_n", existing_dead_n)
    validation.require_positive("safety_factor_bp", safety_factor_bp)
    _require_factor_bp("safety_factor_bp", safety_factor_bp)
    required_n = uplift_n * safety_factor_bp // 10000
    shortfall_n = required_n - existing_dead_n
    if shortfall_n <= 0:
        return 0
    return -(-shortfall_n * 100 // 981)


def uplift_margin_bp(resisting_n: int, uplift_n: int) -> int | None:
    """Excess resisting force over uplift, in basis points of uplift.

    Returns None when uplift is zero because the margin ratio has no
    denominator; a negative margin means uplift wins and is kept.
    """
    validation.require_non_negative("resisting_n", resisting_n)
    validation.require_non_negative("uplift_n", uplift_n)
    if uplift_n == 0:
        return None
    return (resisting_n - uplift_n) * 10000 // uplift_n


def roof_load_kg_per_m2_x10(total_mass_kg: int, roof_area_m2_x10: int) -> int:
    """Distributed roof loading in tenths of a kilogram per square metre.

    Stating the result in tenths keeps small arrays distinguishable
    without leaving integer arithmetic; division floors.
    """
    validation.require_non_negative("total_mass_kg", total_mass_kg)
    validation.require_positive("roof_area_m2_x10", roof_area_m2_x10)
    return total_mass_kg * 100 // roof_area_m2_x10


def rail_span_deflection_mm_x10(span_mm: int, load_n: int, flexural_rigidity_n_mm2: int) -> int:
    """Mid-span deflection under the stated simply supported beam model.

    A central point load on a simply supported rail deflects by
    load times span cubed over forty-eight times the flexural
    rigidity; the result is tenths of a millimetre, floored.
    """
    validation.require_positive("span_mm", span_mm)
    validation.require_non_negative("load_n", load_n)
    validation.require_positive("flexural_rigidity_n_mm2", flexural_rigidity_n_mm2)
    numerator = load_n * span_mm**3 * 10
    return numerator // (48 * flexural_rigidity_n_mm2)


def anchor_pullout_factor_bp(capacity_n: int, demand_n: int) -> int | None:
    """Anchor pull-out capacity as basis points of the demand on it.

    A factor of 10000 bp is exactly enough; below that the anchor is
    undersized. Zero demand returns None for lack of a denominator.
    """
    validation.require_non_negative("capacity_n", capacity_n)
    validation.require_non_negative("demand_n", demand_n)
    if demand_n == 0:
        return None
    return capacity_n * 10000 // demand_n


def torque_preload_n(torque_nm_x10: int, bolt_diameter_mm: int, nut_factor_bp: int) -> int:
    """Bolt preload from tightening torque under the nut-factor model.

    Preload is torque divided by nut factor times bolt diameter, with
    torque in tenths of a newton metre and the nut factor in basis
    points, so 2000 bp states the usual 0.20 friction factor.
    """
    validation.require_non_negative("torque_nm_x10", torque_nm_x10)
    validation.require_positive("bolt_diameter_mm", bolt_diameter_mm)
    validation.require_positive("nut_factor_bp", nut_factor_bp)
    if nut_factor_bp > 10000:
        raise errors.InputError(
            "bp_over_10000_nut_factor_bp", "nut_factor_bp must not exceed 10000"
        )
    return torque_nm_x10 * 1_000_000 // (nut_factor_bp * bolt_diameter_mm)


def dead_load_total_n(module_mass_kg: int, rail_mass_kg: int, ballast_mass_kg: int) -> int:
    """Combined dead load of modules, rails and ballast in newtons.

    The three masses are summed before conversion so rounding happens
    once, at the stated gravity of 981 hundredths, floored.
    """
    validation.require_non_negative("module_mass_kg", module_mass_kg)
    validation.require_non_negative("rail_mass_kg", rail_mass_kg)
    validation.require_non_negative("ballast_mass_kg", ballast_mass_kg)
    total_kg = module_mass_kg + rail_mass_kg + ballast_mass_kg
    return total_kg * 981 // 100


def live_load_combination_n(
    dead_n: int,
    live_n: int,
    wind_n: int,
    dead_factor_bp: int,
    live_factor_bp: int,
    wind_factor_bp: int,
) -> int:
    """Factored combination of dead, live and wind loads in newtons.

    Each load carries its own factor in basis points; the weighted
    sum is divided once so no term is rounded before combining.
    """
    validation.require_non_negative("dead_n", dead_n)
    validation.require_non_negative("live_n", live_n)
    validation.require_non_negative("wind_n", wind_n)
    _require_factor_bp("dead_factor_bp", dead_factor_bp)
    _require_factor_bp("live_factor_bp", live_factor_bp)
    _require_factor_bp("wind_factor_bp", wind_factor_bp)
    weighted = dead_n * dead_factor_bp + live_n * live_factor_bp + wind_n * wind_factor_bp
    return weighted // 10000


def seismic_coefficient_bp(site_accel_bp_of_g: int, importance_bp: int) -> int:
    """Design seismic coefficient from site acceleration and importance.

    Site acceleration is basis points of gravity, so 2000 states a
    fifth of g, and the importance factor scales it in basis points
    where 10000 is an ordinary building.
    """
    validation.require_non_negative("site_accel_bp_of_g", site_accel_bp_of_g)
    if site_accel_bp_of_g > 10000:
        raise errors.InputError("accel_over_g", "site_accel_bp_of_g must not exceed 10000")
    validation.require_positive("importance_bp", importance_bp)
    _require_factor_bp("importance_bp", importance_bp)
    return site_accel_bp_of_g * importance_bp // 10000


def mounting_clamp_count(modules_per_row: int, rows: int) -> int:
    """Clamps for a rectangular array under the two-rail stated model.

    Each row sits on two rails and needs a clamp at every module
    boundary plus both ends, which is modules plus one per rail.
    """
    validation.require_positive("modules_per_row", modules_per_row)
    validation.require_positive("rows", rows)
    return rows * 2 * (modules_per_row + 1)
