"""Design-code snow load arithmetic: factors, drift and sliding snow.

Loads are integer grams per square metre, depths integer millimetres,
density integer kilograms per cubic metre (so depth times density is
already grams per square metre), masses integer grams and code factors
basis points (bp).  Each factor truncates toward zero as it is applied,
in the order stated.  Unknown denominators return ``None``; inputs a
design code cannot describe are refused with a typed error.
"""

from __future__ import annotations

from solarline import validation

__all__ = [
    "clearance_mm",
    "clearance_ratio_bp",
    "drift_depth_mm",
    "drift_load_grams_per_m2",
    "ground_snow_load_grams_per_m2",
    "importance_factored_load_grams_per_m2",
    "meltwater_litres",
    "retained_load_after_melt_grams_per_m2",
    "roof_snow_load_grams_per_m2",
    "sliding_snow_load_grams_per_m2",
    "snow_guard_count",
    "snow_shed_grams_per_metre",
    "snow_weight_newtons",
    "total_snow_mass_grams",
    "unbalanced_load_grams_per_m2",
]


def ground_snow_load_grams_per_m2(depth_mm: int, density_kg_per_m3: int) -> int:
    """Ground snow areal mass from a measured depth and its density."""
    validation.require_non_negative("depth_mm", depth_mm)
    validation.require_non_negative("density_kg_per_m3", density_kg_per_m3)
    return depth_mm * density_kg_per_m3


def roof_snow_load_grams_per_m2(
    ground: int, exposure_bp: int, thermal_bp: int, slope_bp: int
) -> int:
    """Ground load reduced by exposure, thermal and slope factors in turn."""
    validation.require_non_negative("ground", ground)
    validation.require_bp("exposure_bp", exposure_bp, maximum=15_000)
    validation.require_bp("thermal_bp", thermal_bp, maximum=15_000)
    validation.require_bp("slope_bp", slope_bp, maximum=15_000)
    after_exposure = ground * exposure_bp // validation.FULL_BP
    after_thermal = after_exposure * thermal_bp // validation.FULL_BP
    return after_thermal * slope_bp // validation.FULL_BP


def importance_factored_load_grams_per_m2(roof_load: int, importance_bp: int) -> int:
    """Roof load scaled by the occupancy importance factor."""
    validation.require_non_negative("roof_load", roof_load)
    validation.require_bp("importance_bp", importance_bp, maximum=20_000)
    return roof_load * importance_bp // validation.FULL_BP


def drift_load_grams_per_m2(ground: int, drift_factor_bp: int) -> int:
    """Local drift surcharge against a parapet or a higher roof step."""
    validation.require_bp("drift_factor_bp", drift_factor_bp, maximum=40_000)
    validation.require_non_negative("ground", ground)
    return ground * drift_factor_bp // validation.FULL_BP


def drift_depth_mm(drift_load: int, density_kg_per_m3: int) -> int:
    """Depth a drift load stands at, given the density of drifted snow."""
    validation.require_non_negative("drift_load", drift_load)
    validation.require_positive("density_kg_per_m3", density_kg_per_m3)
    return drift_load // density_kg_per_m3


def sliding_snow_load_grams_per_m2(roof_load: int, sliding_bp: int) -> int:
    """Portion of the roof load expected to slide off a pitched array."""
    validation.require_non_negative("roof_load", roof_load)
    validation.require_bp("sliding_bp", sliding_bp)
    return roof_load * sliding_bp // validation.FULL_BP


def snow_shed_grams_per_metre(sliding_load: int, slope_length_mm: int) -> int:
    """Snow arriving at the eave per metre of eave, down the slope length."""
    validation.require_non_negative("sliding_load", sliding_load)
    validation.require_non_negative("slope_length_mm", slope_length_mm)
    return sliding_load * slope_length_mm // 1_000


def retained_load_after_melt_grams_per_m2(load: int, melt_bp: int) -> int:
    """Load still on the roof after the stated share has melted away."""
    validation.require_non_negative("load", load)
    validation.require_bp("melt_bp", melt_bp)
    return load * (validation.FULL_BP - melt_bp) // validation.FULL_BP


def clearance_mm(parapet_height_mm: int, drift_depth: int) -> int:
    """Signed freeboard above a drift; negative means buried at the edge."""
    validation.require_non_negative("parapet_height_mm", parapet_height_mm)
    validation.require_non_negative("drift_depth", drift_depth)
    return parapet_height_mm - drift_depth


def clearance_ratio_bp(parapet_height_mm: int, drift_depth: int) -> int | None:
    """Parapet height against drift depth; unknown with no drift."""
    validation.require_non_negative("parapet_height_mm", parapet_height_mm)
    validation.require_non_negative("drift_depth", drift_depth)
    if drift_depth == 0:
        return None
    return parapet_height_mm * validation.FULL_BP // drift_depth


def total_snow_mass_grams(load_per_m2: int, area_m2: int) -> int:
    """Whole-roof snow mass from a uniform design load."""
    validation.require_non_negative("load_per_m2", load_per_m2)
    validation.require_non_negative("area_m2", area_m2)
    return load_per_m2 * area_m2


def snow_guard_count(run_length_mm: int, spacing_mm: int) -> int:
    """Guards along an eave run at a maximum spacing, rounded up."""
    validation.require_non_negative("run_length_mm", run_length_mm)
    validation.require_positive("spacing_mm", spacing_mm)
    return validation.ceil_div(run_length_mm, spacing_mm)


def snow_weight_newtons(mass_grams: int) -> int:
    """Weight force of a snow mass at 9.81 metres per second squared."""
    validation.require_non_negative("mass_grams", mass_grams)
    return mass_grams * 981 // 100_000


def unbalanced_load_grams_per_m2(windward: int, leeward: int) -> int:
    """Signed leeward excess in the unbalanced drift load case."""
    validation.require_non_negative("windward", windward)
    validation.require_non_negative("leeward", leeward)
    return leeward - windward


def meltwater_litres(load_per_m2: int, area_m2: int) -> int:
    """Meltwater volume from a snow load, a kilogram to the litre."""
    validation.require_non_negative("load_per_m2", load_per_m2)
    validation.require_non_negative("area_m2", area_m2)
    return load_per_m2 * area_m2 // 1_000
