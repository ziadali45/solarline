"""Agrivoltaics arithmetic for crops grown under and between rows.

Ratios are basis points (bp, 10_000 bp is 100%): the shading
fraction is the share of the field the modules cover, yield ratios
compare the dual-use field against single-use references, and the
land equivalent ratio sums the crop and energy ratios so a figure
above 10_000 bp means the shared field out-produces separate ones.
Areas are square millimetres, heights are millimetres, water is
litres and crop mass is grams.  All arithmetic is exact integer
arithmetic; savings and yields are floored so benefits are never
overstated, and impossible geometry is refused, not corrected.

The questions these functions answer are the ones a farmer and a
developer negotiate over one field: how much of it the modules
shade, whether the shared field beats separate fields, whether
the crop and its machinery fit under the steel, how much
irrigation the shade saves, what harvest survives the shading,
and how much land is left plantable once posts and access lanes
are taken out.  Energy yield itself belongs to the yield model;
this module prices the agricultural side of the bargain.
"""

from __future__ import annotations

from solarline import validation
from solarline.errors import InputError

__all__ = [
    "crop_shading_fraction_bp",
    "crop_yield_under_panels_grams",
    "irrigation_saving_litres",
    "land_equivalent_ratio_bp",
    "panel_clearance_mm",
    "usable_crop_area_mm2",
]


def crop_shading_fraction_bp(panel_area_mm2: int, field_area_mm2: int) -> int:
    """Share of the field shaded by modules, in bp of the field area.

    The panel footprint over the field area, floored to whole bp.
    Panels covering more ground than the field contains are a
    contradiction and are refused, as is a field of zero area: a
    shading fraction for land that does not exist is not zero, it is
    meaningless.  An empty field with no panels shades nothing.

    Shading fraction is the master variable of the design: it
    drives the irrigation saving and the crop loss below, and
    it is set by row pitch and module width long before any
    crop is chosen, which is why it is computed from areas the
    layout already knows rather than asserted as a percentage.
    """
    validation.require_non_negative("panel_area_mm2", panel_area_mm2)
    validation.require_positive("field_area_mm2", field_area_mm2)
    fraction = validation.ratio_bp(
        "panel_area_mm2", panel_area_mm2, "field_area_mm2", field_area_mm2
    )
    if fraction is None:  # pragma: no cover - field area is positive
        raise InputError("bad_value", "field_area_mm2 must be positive")
    return fraction


def land_equivalent_ratio_bp(
    crop_yield_ratio_bp: int,
    energy_yield_ratio_bp: int,
) -> int:
    """Land equivalent ratio: crop ratio plus energy ratio, in bp.

    Each ratio compares the dual-use field with the single-use field
    it replaces: crops at 8_000 bp of open-field yield plus energy
    at 7_000 bp of a dedicated array give 15_000 bp, meaning one
    shared hectare does the work of one and a half separate ones.
    Neither ratio alone may exceed the single-use reference, so a
    component above 10_000 bp is refused rather than summed.

    The ratio is the headline claim of any agrivoltaics proposal
    and the figure a landowner should interrogate: above
    10_000 bp the shared field genuinely out-produces separate
    ones, at or below it the project is a solar farm with a
    crop underneath and should be priced as one.
    """
    validation.require_bp("crop_yield_ratio_bp", crop_yield_ratio_bp)
    validation.require_bp("energy_yield_ratio_bp", energy_yield_ratio_bp)
    return crop_yield_ratio_bp + energy_yield_ratio_bp


def panel_clearance_mm(
    panel_low_edge_mm: int,
    crop_height_mm: int,
    safety_margin_mm: int,
) -> int:
    """Headroom between the crop canopy and the panel low edge.

    The low edge must clear the mature crop plus the safety margin
    machinery and workers need; what remains is the clearance.  A
    negative remainder means the design does not fit the crop, which
    is refused as a typed error instead of reported as a negative
    clearance someone might build to.  Exactly touching the margin
    leaves zero clearance and is allowed, barely.

    Clearance is bought with steel: every millimetre of low-edge
    height costs structure and wind load, so the margin is a
    negotiated figure covering the tallest machine that must
    pass, the crop at its wettest and heaviest, and the worker
    who has to reach the modules above both.
    """
    validation.require_positive("panel_low_edge_mm", panel_low_edge_mm)
    validation.require_non_negative("crop_height_mm", crop_height_mm)
    validation.require_non_negative("safety_margin_mm", safety_margin_mm)
    clearance = panel_low_edge_mm - crop_height_mm - safety_margin_mm
    if clearance < 0:
        raise InputError(
            "insufficient_clearance",
            "panel_low_edge_mm does not clear crop_height_mm plus safety_margin_mm",
        )
    return clearance


def irrigation_saving_litres(
    baseline_litres: int,
    shading_fraction_bp: int,
    saving_efficiency_bp: int,
) -> int:
    """Water saved because panel shade slows soil evaporation.

    Only the shaded share of the field saves water, and only the
    efficiency share of that shade converts into saved irrigation:
    the baseline, the shading fraction and the efficiency multiply
    over 10_000 squared.  The result is floored so a water budget
    never banks litres the shade did not save, and an unshaded
    field honestly saves nothing.

    In dry regions this saving can be worth more than the crop
    it protects, and it is also the easiest figure to oversell:
    the efficiency share exists so a proposal must state how
    much of the shade it claims as saved water, in the open,
    where an agronomist can argue with it.
    """
    validation.require_non_negative("baseline_litres", baseline_litres)
    validation.require_bp("shading_fraction_bp", shading_fraction_bp)
    validation.require_bp("saving_efficiency_bp", saving_efficiency_bp)
    saved = baseline_litres * shading_fraction_bp * saving_efficiency_bp
    return saved // 100_000_000


def crop_yield_under_panels_grams(
    open_field_yield_grams: int,
    shading_fraction_bp: int,
    shade_tolerance_bp: int,
) -> int:
    """Crop mass expected under the array, in grams.

    Shade costs yield only beyond what the crop tolerates: the loss
    share is the shading fraction scaled by the intolerant share,
    so a fully shade-tolerant crop loses nothing and a fully
    intolerant one loses the whole shaded fraction.  Both steps are
    floored, understating rather than overstating the harvest, and
    an unshaded field yields its open-field mass unchanged.

    Shade-tolerant crops -- leafy greens, herbs, pasture -- sit
    near the top of the tolerance scale and lose almost
    nothing, which is why they dominate early agrivoltaics;
    sun-hungry cereals sit near the bottom and need the wide
    row spacing the shading fraction then reflects.
    """
    validation.require_non_negative("open_field_yield_grams", open_field_yield_grams)
    validation.require_bp("shading_fraction_bp", shading_fraction_bp)
    validation.require_bp("shade_tolerance_bp", shade_tolerance_bp)
    loss_bp = shading_fraction_bp * (10_000 - shade_tolerance_bp) // 10_000
    return open_field_yield_grams * (10_000 - loss_bp) // 10_000


def usable_crop_area_mm2(
    field_area_mm2: int,
    panel_footprint_mm2: int,
    access_area_mm2: int,
) -> int:
    """Field area left plantable after posts, panels and access lanes.

    The panel footprint and the access area for machinery come off
    the field; what remains can be cropped.  Footprint and access
    together exceeding the field is impossible geometry and is
    refused, while exactly consuming the field leaves an honest
    zero: an array with no room for crops is a solar farm, and the
    figure says so.

    Access lanes are the contested term: too narrow and the
    farmer cannot work the field, too wide and the energy yield
    per hectare falls below what the land rent requires, so
    the usable area is reported as its own figure rather than
    folded silently into a yield ratio.
    """
    validation.require_positive("field_area_mm2", field_area_mm2)
    validation.require_non_negative("panel_footprint_mm2", panel_footprint_mm2)
    validation.require_non_negative("access_area_mm2", access_area_mm2)
    usable = field_area_mm2 - panel_footprint_mm2 - access_area_mm2
    if usable < 0:
        raise InputError(
            "bad_value",
            "panel_footprint_mm2 plus access_area_mm2 exceeds field_area_mm2",
        )
    return usable
