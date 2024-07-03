"""Roof structural load arithmetic for a PV array, in exact integers.

Areal loads are integer grams per square metre, masses integer grams,
lengths integer millimetres and shares basis points (bp).  Division
truncates toward zero, signed margins included.  A figure whose
denominator is absent returns ``None`` (unknown), never a fabricated
zero, and contradictory counts are refused, never clamped.
"""

from __future__ import annotations

from solarline.validation import (
    FULL_BP,
    ceil_div,
    ratio_bp,
    require_bp,
    require_non_negative,
    require_positive,
)

__all__ = [
    "additional_panels_by_reserve",
    "array_dead_load_grams_per_m2",
    "ballast_block_count",
    "ballast_grams_per_m2",
    "dead_load_share_bp",
    "factored_load_grams_per_m2",
    "max_feet_spacing_mm",
    "point_load_grams",
    "point_load_pressure_grams_per_m2",
    "reserve_capacity_grams_per_m2",
    "reserve_utilisation_bp",
    "safety_margin_bp",
    "total_ballast_grams",
    "total_service_load_grams_per_m2",
]


def array_dead_load_grams_per_m2(module: int, racking: int, cabling: int) -> int:
    """Permanent areal weight of modules, racking and cabling together."""
    require_non_negative("module", module)
    require_non_negative("racking", racking)
    require_non_negative("cabling", cabling)
    return module + racking + cabling


def total_service_load_grams_per_m2(dead: int, live: int) -> int:
    """Unfactored dead plus live load the deck actually carries."""
    require_non_negative("dead", dead)
    require_non_negative("live", live)
    return dead + live


def factored_load_grams_per_m2(
    dead: int, live: int, dead_factor_bp: int, live_factor_bp: int
) -> int:
    """Code-factored combination; factors may exceed 100% (10_000 bp)."""
    require_non_negative("dead", dead)
    require_non_negative("live", live)
    require_bp("dead_factor_bp", dead_factor_bp, maximum=30_000)
    require_bp("live_factor_bp", live_factor_bp, maximum=30_000)
    weighted = dead * dead_factor_bp + live * live_factor_bp
    return weighted // FULL_BP


def reserve_capacity_grams_per_m2(allowable: int, existing: int) -> int:
    """Signed spare capacity; negative means the roof is already over."""
    require_non_negative("allowable", allowable)
    require_non_negative("existing", existing)
    return allowable - existing


def reserve_utilisation_bp(applied: int, allowable: int) -> int | None:
    """Applied against allowable; over 10_000 bp is an overload."""
    require_non_negative("applied", applied)
    require_non_negative("allowable", allowable)
    if allowable == 0:
        return None
    return applied * FULL_BP // allowable


def safety_margin_bp(capacity: int, demand: int) -> int | None:
    """Signed headroom of capacity over demand, relative to demand."""
    require_non_negative("capacity", capacity)
    require_non_negative("demand", demand)
    if demand == 0:
        return None
    gap = capacity - demand
    if gap >= 0:
        return gap * FULL_BP // demand
    return -((-gap) * FULL_BP // demand)


def ballast_grams_per_m2(required_total: int, array_dead: int) -> int:
    """Ballast still needed; zero when dead weight already suffices."""
    require_non_negative("required_total", required_total)
    require_non_negative("array_dead", array_dead)
    shortfall = required_total - array_dead
    return shortfall if shortfall > 0 else 0


def total_ballast_grams(ballast_per_m2: int, area_m2: int) -> int:
    """Whole-array ballast mass from its areal weight and footprint."""
    require_non_negative("ballast_per_m2", ballast_per_m2)
    require_non_negative("area_m2", area_m2)
    return ballast_per_m2 * area_m2


def ballast_block_count(total_grams: int, block_grams: int) -> int:
    """Blocks to order for a ballast mass, rounded up, never short."""
    require_non_negative("total_grams", total_grams)
    require_positive("block_grams", block_grams)
    return ceil_div(total_grams, block_grams)


def point_load_grams(total_grams: int, feet: int) -> int | None:
    """Mass landing on one mounting foot; unknown with no feet counted."""
    require_non_negative("total_grams", total_grams)
    require_non_negative("feet", feet)
    if feet == 0:
        return None
    return total_grams // feet


def point_load_pressure_grams_per_m2(point_grams: int, pad_area_mm2: int) -> int | None:
    """Bearing pressure under a foot pad, spread over its contact area."""
    require_non_negative("point_grams", point_grams)
    require_non_negative("pad_area_mm2", pad_area_mm2)
    if pad_area_mm2 == 0:
        return None
    return point_grams * 1_000_000 // pad_area_mm2


def max_feet_spacing_mm(span_mm: int, bays: int) -> int | None:
    """Even spacing when a span is split into equal bays between feet."""
    require_non_negative("span_mm", span_mm)
    require_non_negative("bays", bays)
    if bays == 0:
        return None
    return span_mm // bays


def additional_panels_by_reserve(reserve_per_m2: int, area_m2: int, panel_grams: int) -> int:
    """Whole extra panels the reserve capacity can still carry."""
    require_non_negative("reserve_per_m2", reserve_per_m2)
    require_non_negative("area_m2", area_m2)
    require_positive("panel_grams", panel_grams)
    return reserve_per_m2 * area_m2 // panel_grams


def dead_load_share_bp(dead: int, total: int) -> int | None:
    """Permanent fraction of the total load; unknown with no total."""
    return ratio_bp("dead", dead, "total", total)
