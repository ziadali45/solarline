"""Wind uplift and overturning arithmetic for rooftop arrays.

Pressures are integer newtons per square metre, forces integer
newtons, moments integer newton-millimetres, lengths integer
millimetres and factors basis points (bp, 10_000 bp is a factor of
one).  Division truncates toward zero, signed margins included.  A
per-fastener figure with no fasteners counted returns ``None``
(unknown); impossible inputs are refused with a typed error.
"""

from __future__ import annotations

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
    "ballast_needed_newtons",
    "edge_zone_area_m2",
    "edge_zone_pressure_newtons_per_m2",
    "edge_zone_share_bp",
    "fastener_count_required",
    "fastener_load_newtons",
    "fastener_utilisation_bp",
    "net_uplift_newtons",
    "overturning_margin_bp",
    "overturning_moment_newton_mm",
    "peak_pressure_newtons_per_m2",
    "restoring_moment_newton_mm",
    "total_uplift_newtons",
    "uplift_pressure_newtons_per_m2",
    "velocity_pressure_newtons_per_m2",
]


def velocity_pressure_newtons_per_m2(speed_m_per_s: int) -> int:
    """Dynamic pressure at six tenths of speed squared, the stated model."""
    require_range("speed_m_per_s", speed_m_per_s, 0, 80)
    return 6 * speed_m_per_s * speed_m_per_s // 10


def uplift_pressure_newtons_per_m2(velocity_pressure: int, coefficient_bp: int) -> int:
    """Net uplift pressure once the aerodynamic coefficient is applied."""
    require_non_negative("velocity_pressure", velocity_pressure)
    require_bp("coefficient_bp", coefficient_bp, maximum=30_000)
    return velocity_pressure * coefficient_bp // FULL_BP


def edge_zone_pressure_newtons_per_m2(field_pressure: int, edge_factor_bp: int) -> int:
    """Higher suction in the roof edge zone than in the field of roof."""
    require_non_negative("field_pressure", field_pressure)
    require_bp("edge_factor_bp", edge_factor_bp, maximum=40_000)
    return field_pressure * edge_factor_bp // FULL_BP


def peak_pressure_newtons_per_m2(mean_pressure: int, gust_factor_bp: int) -> int:
    """Gust peak over the mean pressure for the stated gust factor."""
    require_bp("gust_factor_bp", gust_factor_bp, maximum=30_000)
    require_non_negative("mean_pressure", mean_pressure)
    return mean_pressure * gust_factor_bp // FULL_BP


def total_uplift_newtons(pressure: int, area_m2: int) -> int:
    """Whole-array uplift force from a uniform pressure and footprint."""
    require_non_negative("pressure", pressure)
    require_non_negative("area_m2", area_m2)
    return pressure * area_m2


def net_uplift_newtons(uplift: int, dead_weight: int) -> int:
    """Signed uplift left after dead weight; negative stays held down."""
    require_non_negative("uplift", uplift)
    require_non_negative("dead_weight", dead_weight)
    return uplift - dead_weight


def fastener_count_required(net_uplift: int, capacity_each: int) -> int:
    """Fasteners for a net uplift, rounded up; none when held by weight."""
    require_range("net_uplift", net_uplift, -(10**9), 10**9)
    require_positive("capacity_each", capacity_each)
    if net_uplift <= 0:
        return 0
    return ceil_div(net_uplift, capacity_each)


def fastener_load_newtons(total_uplift: int, fasteners: int) -> int | None:
    """Uplift carried by one fastener; unknown if none are counted."""
    require_non_negative("total_uplift", total_uplift)
    require_non_negative("fasteners", fasteners)
    if fasteners == 0:
        return None
    return total_uplift // fasteners


def fastener_utilisation_bp(load: int, capacity: int) -> int | None:
    """Fastener load against its rated capacity; over full is failure."""
    require_non_negative("load", load)
    require_non_negative("capacity", capacity)
    if capacity == 0:
        return None
    return load * FULL_BP // capacity


def overturning_moment_newton_mm(uplift: int, lever_arm_mm: int) -> int:
    """Moment trying to tip the array about its leeward edge."""
    require_non_negative("uplift", uplift)
    require_non_negative("lever_arm_mm", lever_arm_mm)
    return uplift * lever_arm_mm


def restoring_moment_newton_mm(weight: int, base_width_mm: int) -> int:
    """Weight acting at the base centre resists tipping about the edge."""
    require_non_negative("weight", weight)
    require_non_negative("base_width_mm", base_width_mm)
    return weight * base_width_mm // 2


def overturning_margin_bp(restoring: int, overturning: int) -> int | None:
    """Signed restoring headroom relative to the overturning moment."""
    require_non_negative("restoring", restoring)
    require_non_negative("overturning", overturning)
    if overturning == 0:
        return None
    excess = restoring - overturning
    if excess < 0:
        return -((-excess) * FULL_BP // overturning)
    return excess * FULL_BP // overturning


def edge_zone_area_m2(perimeter_m: int, zone_width_mm: int) -> int:
    """Edge strip area around the perimeter, corners counted in the strip."""
    require_non_negative("perimeter_m", perimeter_m)
    require_non_negative("zone_width_mm", zone_width_mm)
    return perimeter_m * zone_width_mm // 1_000


def edge_zone_share_bp(edge_area_m2: int, roof_area_m2: int) -> int | None:
    """Fraction of the roof lying in the high-suction edge zone."""
    return ratio_bp("edge_area_m2", edge_area_m2, "roof_area_m2", roof_area_m2)


def ballast_needed_newtons(uplift: int, dead_weight: int, safety_factor_bp: int) -> int:
    """Ballast force so dead weight meets factored uplift; zero if met."""
    require_non_negative("uplift", uplift)
    require_non_negative("dead_weight", dead_weight)
    require_bp("safety_factor_bp", safety_factor_bp, maximum=30_000)
    required = uplift * safety_factor_bp // FULL_BP
    return required - dead_weight if required > dead_weight else 0
