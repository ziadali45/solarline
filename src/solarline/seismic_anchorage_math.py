"""Seismic anchorage design arithmetic for array support steel.

Forces are integer newtons, moments newton-millimetres, lengths
millimetres and factors basis points (bp).  Division
truncates toward zero.  A per-anchor figure with no anchors returns
``None`` (unknown); contradictory counts are refused, never clamped.
"""

from __future__ import annotations

from solarline import validation
from solarline.errors import InputError

__all__ = [
    "anchor_margin_bp",
    "anchor_shear_newtons",
    "anchor_tension_newtons",
    "anchors_required",
    "combined_anchor_utilisation_bp",
    "component_force_newtons",
    "design_base_shear_newtons",
    "drift_limit_margin_mm",
    "drift_mm",
    "ductility_reduced_demand_newtons",
    "period_estimate_ms",
    "redundancy_share_bp",
    "residual_capacity_newtons",
    "spectral_base_shear_newtons",
]


def spectral_base_shear_newtons(weight: int, spectral_bp: int) -> int:
    """Base shear from seismic weight at the spectral acceleration."""
    validation.require_non_negative("weight", weight)
    validation.require_bp("spectral_bp", spectral_bp, maximum=30_000)
    return weight * spectral_bp // validation.FULL_BP


def design_base_shear_newtons(weight: int, spectral_bp: int, importance_bp: int) -> int:
    """Spectral shear raised by the occupancy importance factor."""
    validation.require_non_negative("weight", weight)
    validation.require_bp("spectral_bp", spectral_bp, maximum=30_000)
    validation.require_bp("importance_bp", importance_bp, maximum=20_000)
    spectral = weight * spectral_bp // validation.FULL_BP
    return spectral * importance_bp // validation.FULL_BP


def ductility_reduced_demand_newtons(demand: int, ductility_bp: int) -> int:
    """Elastic demand divided by the ductility the detailing can offer."""
    validation.require_non_negative("demand", demand)
    validation.require_range("ductility_bp", ductility_bp, validation.FULL_BP, 80_000)
    return demand * validation.FULL_BP // ductility_bp


def anchor_shear_newtons(total_shear: int, anchors: int) -> int | None:
    """Shear on one anchor; unknown when no anchors are counted."""
    validation.require_non_negative("total_shear", total_shear)
    validation.require_non_negative("anchors", anchors)
    if anchors == 0:
        return None
    return total_shear // anchors


def anchor_tension_newtons(moment: int, spacing_mm: int, anchors: int) -> int | None:
    """Tension from an overturning couple shared by the tension anchors."""
    validation.require_non_negative("moment", moment)
    validation.require_positive("spacing_mm", spacing_mm)
    validation.require_non_negative("anchors", anchors)
    if anchors == 0:
        return None
    return moment // (spacing_mm * anchors)


def combined_anchor_utilisation_bp(shear: int, s_cap: int, tension: int, t_cap: int) -> int:
    """Linear shear-plus-tension interaction against both capacities."""
    validation.require_non_negative("shear", shear)
    validation.require_positive("s_cap", s_cap)
    validation.require_non_negative("tension", tension)
    validation.require_positive("t_cap", t_cap)
    shear_share = shear * validation.FULL_BP // s_cap
    tension_share = tension * validation.FULL_BP // t_cap
    return shear_share + tension_share


def anchor_margin_bp(capacity: int, demand: int) -> int | None:
    """Signed capacity headroom relative to anchor demand."""
    validation.require_non_negative("capacity", capacity)
    validation.require_non_negative("demand", demand)
    if demand == 0:
        return None
    headroom = capacity - demand
    sign = 1 if headroom >= 0 else -1
    return sign * (abs(headroom) * validation.FULL_BP // demand)


def anchors_required(total_demand: int, capacity_each: int) -> int:
    """Anchors for a total demand at one rating each, rounded up."""
    validation.require_non_negative("total_demand", total_demand)
    validation.require_positive("capacity_each", capacity_each)
    return validation.ceil_div(total_demand, capacity_each)


def redundancy_share_bp(anchors_failed: int, anchors_total: int) -> int | None:
    """Share of the anchor group assumed lost in the redundancy check."""
    return validation.ratio_bp("anchors_failed", anchors_failed, "anchors_total", anchors_total)


def residual_capacity_newtons(capacity_each: int, total: int, failed: int) -> int:
    """Group capacity left after the assumed anchor failures."""
    validation.require_non_negative("capacity_each", capacity_each)
    validation.require_non_negative("total", total)
    validation.require_non_negative("failed", failed)
    if failed > total:
        raise InputError("bad_value", "failed must not exceed total")
    return capacity_each * (total - failed)


def component_force_newtons(weight: int, height_mm: int, total_mm: int) -> int | None:
    """Height-distributed force on a component up the structure."""
    validation.require_non_negative("weight", weight)
    validation.require_non_negative("height_mm", height_mm)
    validation.require_non_negative("total_mm", total_mm)
    if height_mm > total_mm:
        raise InputError("bad_value", "height_mm must not exceed total_mm")
    if total_mm == 0:
        return None
    return weight * height_mm // total_mm


def drift_mm(storey_height_mm: int, drift_bp: int) -> int:
    """Inter-storey drift from a drift ratio over the storey height."""
    validation.require_non_negative("storey_height_mm", storey_height_mm)
    validation.require_bp("drift_bp", drift_bp, maximum=5_000)
    return storey_height_mm * drift_bp // validation.FULL_BP


def drift_limit_margin_mm(allowable_mm: int, drift: int) -> int:
    """Signed drift allowance left; negative is over the limit."""
    validation.require_non_negative("allowable_mm", allowable_mm)
    validation.require_non_negative("drift", drift)
    return allowable_mm - drift


def period_estimate_ms(building_height_mm: int) -> int:
    """Rough fundamental period at a tenth of a second per metre."""
    validation.require_range("building_height_mm", building_height_mm, 0, 300_000)
    return building_height_mm // 10
