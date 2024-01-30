"""Shading arithmetic for photovoltaic array layout, in exact integers.

Lengths are millimetres, angles are whole degrees, energy is watt-hours
and every share or loss is basis points, where 10000 bp is the whole.
No float ever enters a result: where trigonometry would normally be
used, this module states a rational model that can be reproduced by
hand and that is exact at the angles a surveyor actually checks.

The obstruction model maps a height-to-distance pair onto an elevation
angle as ``90 * height / (height + distance)``.  It is exact when the
obstruction is level with the array (0 degrees), when height equals
distance (45 degrees) and in the limit of an obstruction overhead
(90 degrees), and it rises monotonically between those points.  The
shadow model uses the cotangent approximation ``(90 - elevation) /
elevation``, exact at 45 degrees, so a shadow is as long as the object
casting it when the sun stands at 45 degrees, longer below that and
shorter above it.  Panel tilt uses the parabolic sine approximation
``tilt * (180 - tilt) / 8100`` and its cosine companion ``(8100 -
tilt * tilt) / 8100``; both are exact at 0 and 90 degrees.

Shading loss is not assumed equal to the shaded area.  A shaded cell
can drag down the unshaded remainder of its string, so the caller
states a mismatch loss that applies to the unshaded share and the two
compound: the shaded share is lost outright and the mismatch takes
its stated share of what remains.  Annual derate weights the loss
while shaded by the shaded share of daylight hours, which is how a
brief winter shadow becomes a small annual figure.

Nothing is clamped or silently corrected.  Negative lengths, angles
outside the band a model covers, a shaded overlap larger than the
panel it falls on and non-integer readings all raise ``InputError``
with a stable code, so a bad survey figure is refused at the boundary
instead of producing a plausible-looking layout.
"""

from __future__ import annotations

from solarline import validation
from solarline.errors import InputError

__all__ = [
    "annual_shading_derate_bp",
    "obstruction_elevation_deg",
    "row_spacing_to_avoid_shading_mm",
    "shaded_fraction_bp",
    "shading_loss_bp",
    "shadow_length_mm",
]


def _require_int(field: str, value: int) -> int:
    """Refuse ``None``, booleans and other non-integer readings.

    The shared validators compare values directly, so a missing or
    mistyped reading must be turned into a typed refusal here rather
    than leaking a ``TypeError`` to the caller.
    """
    if type(value) is not int:
        raise InputError("bad_value", f"{field} must be a whole number")
    return value


def _require_elevation(field: str, value: int) -> int:
    """Refuse a sun elevation outside the band the shadow model covers."""
    _require_int(field, value)
    return validation.require_range(field, value, 1, 90)


def obstruction_elevation_deg(obstruction_height_mm: int, distance_mm: int) -> int:
    """Elevation angle subtended by an obstruction above the array.

    ``obstruction_height_mm`` is how far the top of the obstruction
    rises above the plane of the modules and ``distance_mm`` is the
    horizontal distance from the modules to its base.  The result is
    the angle below which the sun is hidden behind the obstruction:
    whenever the sun's elevation is at or under it, the array is in
    shade.  Equal height and distance give exactly 45 degrees.
    """
    _require_int("obstruction_height_mm", obstruction_height_mm)
    _require_int("distance_mm", distance_mm)
    validation.require_non_negative("obstruction_height_mm", obstruction_height_mm)
    validation.require_positive("distance_mm", distance_mm)
    total = obstruction_height_mm + distance_mm
    return 90 * obstruction_height_mm // total


def shadow_length_mm(obstruction_height_mm: int, sun_elevation_deg: int) -> int:
    """Length of shadow a vertical obstruction casts on level ground.

    The cotangent of the sun elevation is modelled as ``(90 -
    elevation) / elevation``, so the shadow equals the obstruction
    height at 45 degrees, trebles it at 22 degrees (model value) and
    shrinks to nothing with the sun overhead at 90 degrees.  A sun
    elevation of zero is refused: the shadow would be unbounded and
    no finite setback could be derived from it.
    """
    _require_int("obstruction_height_mm", obstruction_height_mm)
    validation.require_non_negative("obstruction_height_mm", obstruction_height_mm)
    _require_elevation("sun_elevation_deg", sun_elevation_deg)
    if sun_elevation_deg == 90:
        return 0
    return obstruction_height_mm * (90 - sun_elevation_deg) // sun_elevation_deg


def shaded_fraction_bp(shadow_overlap_mm: int, panel_length_mm: int) -> int:
    """Share of a panel's length covered by shadow, in basis points.

    ``shadow_overlap_mm`` is the length of panel, measured along its
    slope, that the shadow covers.  An overlap longer than the panel
    itself is a contradiction in the survey figures and is refused
    rather than reported as more than the whole panel.
    """
    _require_int("shadow_overlap_mm", shadow_overlap_mm)
    _require_int("panel_length_mm", panel_length_mm)
    validation.require_positive("panel_length_mm", panel_length_mm)
    share = validation.ratio_bp(
        "shadow_overlap_mm",
        shadow_overlap_mm,
        "panel_length_mm",
        panel_length_mm,
    )
    if share is None:  # Unreachable: the panel length is positive.
        raise InputError("bad_value", "panel_length_mm must be positive")
    return share


def shading_loss_bp(shaded_bp: int, mismatch_bp: int) -> int:
    """Yield loss from partial shading, including string mismatch.

    The shaded share of the array produces nothing.  ``mismatch_bp``
    is the further share of the *unshaded* remainder lost because
    shaded cells limit the current of their string or bypass diodes
    drop whole substrings.  The two compound, so total loss is the
    shaded share plus the mismatch share of what survives it; full
    shade loses everything regardless of the mismatch figure.
    """
    _require_int("shaded_bp", shaded_bp)
    _require_int("mismatch_bp", mismatch_bp)
    validation.require_bp("shaded_bp", shaded_bp)
    validation.require_bp("mismatch_bp", mismatch_bp)
    unshaded_bp = 10000 - shaded_bp
    return shaded_bp + unshaded_bp * mismatch_bp // 10000


def row_spacing_to_avoid_shading_mm(
    panel_length_mm: int,
    tilt_deg: int,
    min_sun_elevation_deg: int,
    clearance_mm: int,
) -> int:
    """Front-to-front row pitch that keeps the next row out of shade.

    The pitch is the panel's ground footprint plus the shadow its
    raised top edge casts at the lowest sun elevation the design
    protects, plus a stated working clearance.  Raising the protected
    elevation (accepting shade earlier and later in the day) or
    flattening the tilt both tighten the pitch; the clearance is
    added verbatim so access requirements stay visible in the sum.
    """
    _require_int("panel_length_mm", panel_length_mm)
    _require_int("tilt_deg", tilt_deg)
    _require_int("clearance_mm", clearance_mm)
    validation.require_positive("panel_length_mm", panel_length_mm)
    validation.require_range("tilt_deg", tilt_deg, 0, 90)
    validation.require_non_negative("clearance_mm", clearance_mm)
    footprint_mm = panel_length_mm * (8100 - tilt_deg * tilt_deg) // 8100
    top_height_mm = panel_length_mm * tilt_deg * (180 - tilt_deg) // 8100
    shadow_mm = shadow_length_mm(top_height_mm, min_sun_elevation_deg)
    return footprint_mm + shadow_mm + clearance_mm


def annual_shading_derate_bp(
    loss_when_shaded_bp: int, shaded_hours: int, daylight_hours: int
) -> int:
    """Annual yield derate from a recurring shading window.

    ``loss_when_shaded_bp`` is the loss while the shadow is on the
    array (see :func:`shading_loss_bp`), weighted by the shaded share
    of the year's daylight hours.  Shaded hours beyond the daylight
    total are refused as contradictory.  The weighting is a plain
    hours share: callers who know the shadow falls in low-yield
    morning hours state that by lowering ``loss_when_shaded_bp``.
    """
    _require_int("loss_when_shaded_bp", loss_when_shaded_bp)
    _require_int("shaded_hours", shaded_hours)
    _require_int("daylight_hours", daylight_hours)
    validation.require_bp("loss_when_shaded_bp", loss_when_shaded_bp)
    validation.require_positive("daylight_hours", daylight_hours)
    share = validation.ratio_bp("shaded_hours", shaded_hours, "daylight_hours", daylight_hours)
    if share is None:  # Unreachable: daylight hours are positive.
        raise InputError("bad_value", "daylight_hours must be positive")
    return loss_when_shaded_bp * share // 10000
