"""Solar geometry and array layout arithmetic in exact integers.

Angles are whole degrees, lengths are millimetres and shares or losses
are basis points (10000 bp is the whole).  Where a trigonometric ratio
would normally appear, this module states a rational model instead of
using floats: sine is approximated by ``tilt * (180 - tilt) / 8100``,
cosine by ``(8100 - tilt * tilt) / 8100`` and the cotangent of the sun
elevation by ``(90 - elevation) / elevation``.  Those models are exact
at 0, 45 (cotangent only) and 90 degrees and are deliberately simple so
every result can be reproduced by hand.  Orientation loss grows with
the square of the angular deviation, reaching 10000 bp only when the
array faces fully away from the stated optimum.  Nothing is clamped:
out-of-range angles and impossible layouts raise ``InputError``.
"""

from __future__ import annotations

from solarline.errors import InputError
from solarline.validation import require_non_negative, require_positive


def _require_degrees(field: str, value: int, maximum: int) -> int:
    """Refuse an angle outside the closed range its caller allows."""
    if not 0 <= value <= maximum:
        raise InputError("bad_value", f"{field} must be between 0 and {maximum}")
    return value


def _require_bp(field: str, value: int) -> int:
    """Refuse a basis-point share outside the whole it describes."""
    if not 0 <= value <= 10000:
        raise InputError("bad_value", f"{field} must be between 0 and 10000")
    return value


def tilt_deviation_loss_bp(tilt_deg: int, optimal_tilt_deg: int) -> int:
    """Yield penalty for mounting flatter or steeper than the optimum."""
    _require_degrees("tilt_deg", tilt_deg, 90)
    _require_degrees("optimal_tilt_deg", optimal_tilt_deg, 90)
    deviation = abs(tilt_deg - optimal_tilt_deg)
    return deviation * deviation * 10000 // 8100


def azimuth_deviation_loss_bp(deviation_deg: int) -> int:
    """Yield penalty for facing away from the preferred compass point."""
    _require_degrees("deviation_deg", deviation_deg, 180)
    return deviation_deg * deviation_deg * 10000 // 32400


def combined_orientation_loss_bp(
    tilt_deg: int, optimal_tilt_deg: int, azimuth_deviation_deg: int
) -> int:
    """Tilt and azimuth penalties compounded, not merely added."""
    tilt_loss = tilt_deviation_loss_bp(tilt_deg, optimal_tilt_deg)
    azimuth_loss = azimuth_deviation_loss_bp(azimuth_deviation_deg)
    surviving = (10000 - tilt_loss) * (10000 - azimuth_loss) // 10000
    return 10000 - surviving


def panel_top_height_mm(panel_length_mm: int, tilt_deg: int) -> int:
    """Height of a tilted panel's upper edge above its lower edge."""
    require_positive("panel_length_mm", panel_length_mm)
    _require_degrees("tilt_deg", tilt_deg, 90)
    return panel_length_mm * tilt_deg * (180 - tilt_deg) // 8100


def panel_footprint_depth_mm(panel_length_mm: int, tilt_deg: int) -> int:
    """Ground or roof depth a tilted panel occupies front to back."""
    require_positive("panel_length_mm", panel_length_mm)
    _require_degrees("tilt_deg", tilt_deg, 90)
    return panel_length_mm * (8100 - tilt_deg * tilt_deg) // 8100


def shadow_length_mm(obstacle_height_mm: int, sun_elevation_deg: int) -> int:
    """Shadow cast by a vertical obstacle at a stated sun elevation."""
    require_non_negative("obstacle_height_mm", obstacle_height_mm)
    if not 1 <= sun_elevation_deg <= 89:
        raise InputError("bad_value", "sun_elevation_deg must be between 1 and 89")
    return obstacle_height_mm * (90 - sun_elevation_deg) // sun_elevation_deg


def row_spacing_mm(panel_length_mm: int, tilt_deg: int, min_sun_elevation_deg: int) -> int:
    """Front-to-front pitch keeping the next row clear of shade."""
    footprint = panel_footprint_depth_mm(panel_length_mm, tilt_deg)
    top = panel_top_height_mm(panel_length_mm, tilt_deg)
    return footprint + shadow_length_mm(top, min_sun_elevation_deg)


def ground_coverage_ratio_bp(panel_footprint_depth_mm_value: int, row_pitch_mm: int) -> int:
    """Share of each row pitch actually covered by panel footprint."""
    require_non_negative("panel_footprint_depth_mm", panel_footprint_depth_mm_value)
    require_positive("row_pitch_mm", row_pitch_mm)
    if panel_footprint_depth_mm_value > row_pitch_mm:
        raise InputError("bad_value", "panel_footprint_depth_mm exceeds row_pitch_mm")
    return panel_footprint_depth_mm_value * 10000 // row_pitch_mm


def _fit_count(span_mm: int, item_mm: int, gap_mm: int, setback_mm: int) -> int:
    """Whole items fitting a span after setbacks at both ends."""
    require_positive("span_mm", span_mm)
    require_positive("item_mm", item_mm)
    require_non_negative("gap_mm", gap_mm)
    require_non_negative("setback_mm", setback_mm)
    usable = span_mm - 2 * setback_mm
    if usable < item_mm:
        return 0
    return (usable + gap_mm) // (item_mm + gap_mm)


def roof_rows_fit(roof_depth_mm: int, panel_depth_mm: int, row_gap_mm: int, setback_mm: int) -> int:
    """Rows of panels fitting a roof depth inside its edge setbacks."""
    return _fit_count(roof_depth_mm, panel_depth_mm, row_gap_mm, setback_mm)


def roof_cols_fit(roof_width_mm: int, panel_width_mm: int, col_gap_mm: int, setback_mm: int) -> int:
    """Columns of panels fitting a roof width inside its edge setbacks."""
    return _fit_count(roof_width_mm, panel_width_mm, col_gap_mm, setback_mm)


def roof_usable_panels(
    roof_width_mm: int,
    roof_depth_mm: int,
    panel_width_mm: int,
    panel_depth_mm: int,
    col_gap_mm: int,
    row_gap_mm: int,
    setback_mm: int,
) -> int:
    """Panel count for a rectangular roof under uniform setbacks."""
    cols = roof_cols_fit(roof_width_mm, panel_width_mm, col_gap_mm, setback_mm)
    rows = roof_rows_fit(roof_depth_mm, panel_depth_mm, row_gap_mm, setback_mm)
    return cols * rows


def parapet_shading_loss_bp(
    parapet_height_mm: int, distance_mm: int, sun_elevation_deg: int
) -> int:
    """Share of the parapet shadow falling past the first panel row."""
    require_non_negative("distance_mm", distance_mm)
    shadow = shadow_length_mm(parapet_height_mm, sun_elevation_deg)
    if shadow == 0 or shadow <= distance_mm:
        return 0
    return (shadow - distance_mm) * 10000 // shadow


def horizon_obstruction_loss_bp(obstruction_angle_deg: int, azimuth_span_bp: int) -> int:
    """Sky blocked by a horizon feature across part of the compass."""
    _require_degrees("obstruction_angle_deg", obstruction_angle_deg, 90)
    _require_bp("azimuth_span_bp", azimuth_span_bp)
    return obstruction_angle_deg * azimuth_span_bp // 90


def east_west_split_yield_share_bp(east_capacity_w: int, west_capacity_w: int) -> int | None:
    """East-facing share of a split array; unknown with no capacity."""
    require_non_negative("east_capacity_w", east_capacity_w)
    require_non_negative("west_capacity_w", west_capacity_w)
    total = east_capacity_w + west_capacity_w
    if total == 0:
        return None
    return east_capacity_w * 10000 // total


def tracker_rotation_gain_bp(rotation_range_deg: int) -> int:
    """Yield uplift from single-axis tracking over its swing range."""
    _require_degrees("rotation_range_deg", rotation_range_deg, 60)
    return rotation_range_deg * 50


def bifacial_gain_bp(bifaciality_bp: int, rear_irradiance_bp: int) -> int:
    """Rear-face contribution scaled by how responsive that face is."""
    _require_bp("bifaciality_bp", bifaciality_bp)
    _require_bp("rear_irradiance_bp", rear_irradiance_bp)
    return bifaciality_bp * rear_irradiance_bp // 10000


def albedo_contribution_bp(albedo_bp: int, ground_view_factor_bp: int, bifaciality_bp: int) -> int:
    """Ground-reflected light reaching and converting on the rear face."""
    _require_bp("albedo_bp", albedo_bp)
    _require_bp("ground_view_factor_bp", ground_view_factor_bp)
    _require_bp("bifaciality_bp", bifaciality_bp)
    return albedo_bp * ground_view_factor_bp * bifaciality_bp // 100_000_000


def snow_shedding_angle_adequacy_bp(tilt_deg: int, required_tilt_deg: int) -> int:
    """How far the mounting tilt goes toward shedding snow unaided."""
    _require_degrees("tilt_deg", tilt_deg, 90)
    if not 1 <= required_tilt_deg <= 90:
        raise InputError("bad_value", "required_tilt_deg must be between 1 and 90")
    if tilt_deg >= required_tilt_deg:
        return 10000
    return tilt_deg * 10000 // required_tilt_deg


def inter_row_shading_loss_bp(
    row_pitch_mm: int, panel_length_mm: int, tilt_deg: int, sun_elevation_deg: int
) -> int:
    """Shade penalty when rows sit closer than the clear-sky pitch."""
    require_positive("row_pitch_mm", row_pitch_mm)
    required = row_spacing_mm(panel_length_mm, tilt_deg, sun_elevation_deg)
    if row_pitch_mm >= required:
        return 0
    return (required - row_pitch_mm) * 10000 // required
