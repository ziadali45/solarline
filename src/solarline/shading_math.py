"""Shading loss arithmetic for horizon, row, module and tree shade.

Ratios are basis points (bp, 10_000 bp is 100%), energy is
watt-hours, lengths are millimetres, angles are millidegrees and
currents are milliamps.  All arithmetic is exact integer arithmetic
-- including the setback tangent, evaluated by integer CORDIC
iteration -- and each division states its rounding direction.  A
ratio whose denominator is absent returns ``None``, not zero.
"""

from __future__ import annotations

from collections.abc import Sequence

from solarline import errors, validation

__all__ = [
    "annual_shading_loss_wh",
    "bypass_diode_substring_loss_wh",
    "diffuse_fraction_under_shade_bp",
    "effective_shading_loss_bp",
    "horizon_angle_obstruction_bp",
    "mismatch_loss_bp",
    "row_shading_fraction_bp",
    "setback_distance_mm",
    "shade_adjusted_yield_wh",
    "tree_growth_shade_increase_bp_per_year",
]

# atan(2**-i) in microdegrees for i = 0..23, the CORDIC angle table.
_CORDIC_ATAN_MICRODEGREES = (
    45_000_000,
    26_565_051,
    14_036_243,
    7_125_016,
    3_576_334,
    1_789_911,
    895_174,
    447_614,
    223_811,
    111_906,
    55_953,
    27_976,
    13_988,
    6_994,
    3_497,
    1_749,
    874,
    437,
    219,
    109,
    55,
    27,
    14,
    7,
)

# 1 / K for 24 CORDIC iterations, scaled by 10**9 (gain compensation).
_CORDIC_INVERSE_GAIN = 607_252_935


def _tan_scaled(elevation_millidegrees: int) -> int:
    """Tangent of an elevation angle, scaled by 10**6, via integer CORDIC.

    Rotating a unit vector by the angle in ever-smaller steps keeps
    the whole computation in integers, so setback distances are
    reproducible exactly on every platform.
    """
    x = _CORDIC_INVERSE_GAIN
    y = 0
    remaining_microdegrees = elevation_millidegrees * 1_000
    for step, atan_microdegrees in enumerate(_CORDIC_ATAN_MICRODEGREES):
        if remaining_microdegrees >= 0:
            x, y = x - (y >> step), y + (x >> step)
            remaining_microdegrees -= atan_microdegrees
        else:
            x, y = x + (y >> step), y - (x >> step)
            remaining_microdegrees += atan_microdegrees
    if x <= 0:
        raise errors.InputError(
            "bad_value",
            "elevation_millidegrees must be below a right angle",
        )
    return y * 1_000_000 // x


def horizon_angle_obstruction_bp(elevation_millidegrees: int) -> int:
    """Share of the sky dome blocked by a horizon obstruction, in bp.

    Approximated linearly as elevation over the 90 degrees from
    horizon to zenith, which is the right first-order figure for
    comparing sites before a full horizon profile is surveyed.
    The division floors.
    """
    validation.require_non_negative("elevation_millidegrees", elevation_millidegrees)
    if elevation_millidegrees > 90_000:
        raise errors.InputError(
            "bad_value",
            "elevation_millidegrees must not exceed 90000",
        )
    return elevation_millidegrees * 10_000 // 90_000


def row_shading_fraction_bp(
    shadow_length_mm: int,
    row_gap_mm: int,
    module_width_mm: int,
) -> int:
    """Share of the next row's width covered by the row in front's shadow.

    Only shadow falling beyond the clear gap between rows lands on
    modules, and coverage stops at the full module width however
    long the shadow grows.  The division floors.
    """
    validation.require_non_negative("shadow_length_mm", shadow_length_mm)
    validation.require_non_negative("row_gap_mm", row_gap_mm)
    validation.require_positive("module_width_mm", module_width_mm)
    shaded_mm = shadow_length_mm - row_gap_mm
    if shaded_mm <= 0:
        return 0
    if shaded_mm >= module_width_mm:
        return 10_000
    return shaded_mm * 10_000 // module_width_mm


def bypass_diode_substring_loss_wh(
    module_yield_wh: int,
    substrings_total: int,
    substrings_bypassed: int,
) -> int:
    """Yield lost when bypass diodes short out shaded module substrings.

    A bypassed substring contributes nothing even though only part
    of it may be shaded, so the loss steps in whole substrings
    rather than tracking the shaded area smoothly.  The division
    floors.
    """
    validation.require_non_negative("module_yield_wh", module_yield_wh)
    validation.require_positive("substrings_total", substrings_total)
    validation.require_non_negative("substrings_bypassed", substrings_bypassed)
    if substrings_bypassed > substrings_total:
        raise errors.InputError(
            "bad_value",
            "substrings_bypassed must not exceed substrings_total",
        )
    return module_yield_wh * substrings_bypassed // substrings_total


def mismatch_loss_bp(string_currents_ma: Sequence[int]) -> int | None:
    """Output lost because the weakest string throttles the strongest.

    Measured as the spread between highest and lowest string
    current relative to the highest, since a parallel combiner
    cannot recover the difference.  All-zero currents mean nothing
    was generating, so the loss is unknown.  The division floors.
    """
    if not string_currents_ma:
        raise errors.InputError("bad_value", "string_currents_ma must not be empty")
    for current_ma in string_currents_ma:
        validation.require_non_negative("string_currents_ma", current_ma)
    strongest_ma = max(string_currents_ma)
    if strongest_ma == 0:
        return None
    spread_ma = strongest_ma - min(string_currents_ma)
    return spread_ma * 10_000 // strongest_ma


def annual_shading_loss_wh(
    unshaded_annual_yield_wh: int,
    shading_loss_bp: int,
) -> int:
    """Energy a year's shading removes from the unshaded yield.

    Kept separate from the adjusted yield so reports can show the
    loss itself, the figure that justifies tree work or a redesign.
    The division floors, never overstating the loss.
    """
    validation.require_non_negative("unshaded_annual_yield_wh", unshaded_annual_yield_wh)
    validation.require_bp("shading_loss_bp", shading_loss_bp)
    return unshaded_annual_yield_wh * shading_loss_bp // 10_000


def shade_adjusted_yield_wh(unshaded_yield_wh: int, shading_loss_bp: int) -> int:
    """Yield remaining after shading takes its share.

    Computed from the surviving fraction directly rather than by
    subtracting the floored loss, so the two figures may differ by
    a watt-hour of rounding; each floors on its own terms.
    """
    validation.require_non_negative("unshaded_yield_wh", unshaded_yield_wh)
    validation.require_bp("shading_loss_bp", shading_loss_bp)
    return unshaded_yield_wh * (10_000 - shading_loss_bp) // 10_000


def tree_growth_shade_increase_bp_per_year(
    current_shade_bp: int,
    projected_shade_bp: int,
    years: int,
) -> int:
    """Average yearly growth in shade between now and a projection.

    Rounded up so a maintenance plan based on it is never caught
    out by a fraction of a basis point.  A projection below today's
    shade is not growth -- it implies pruning or felling, a
    different decision -- so it is refused.
    """
    validation.require_bp("current_shade_bp", current_shade_bp)
    validation.require_bp("projected_shade_bp", projected_shade_bp)
    validation.require_positive("years", years)
    if projected_shade_bp < current_shade_bp:
        raise errors.InputError(
            "bad_value",
            "projected_shade_bp must not be below current_shade_bp",
        )
    increase_bp = projected_shade_bp - current_shade_bp
    return -(-increase_bp // years)


def setback_distance_mm(
    obstruction_height_mm: int,
    sun_elevation_millidegrees: int,
) -> int:
    """Ground distance at which an obstruction's shadow just ends.

    From height over the tangent of the sun's elevation: place
    modules at least this far back and the obstruction shades
    nothing at that sun angle.  The division floors.  A sun on or
    below the horizon casts an endless shadow, so a zero elevation
    is refused rather than answered with a huge number.
    """
    validation.require_non_negative("obstruction_height_mm", obstruction_height_mm)
    validation.require_positive("sun_elevation_millidegrees", sun_elevation_millidegrees)
    if sun_elevation_millidegrees >= 90_000:
        raise errors.InputError(
            "bad_value",
            "sun_elevation_millidegrees must be below 90000",
        )
    tan_scaled = _tan_scaled(sun_elevation_millidegrees)
    return obstruction_height_mm * 1_000_000 // tan_scaled


def diffuse_fraction_under_shade_bp(
    diffuse_irradiance_w_per_m2: int,
    global_irradiance_w_per_m2: int,
) -> int | None:
    """Share of irradiance that is diffuse and so survives shading.

    Direct sun is blocked by shade but diffuse skylight largely is
    not, so this fraction bounds how much a shaded module can
    still produce.  No irradiance at all makes the share unknown.
    The division floors.
    """
    validation.require_non_negative("diffuse_irradiance_w_per_m2", diffuse_irradiance_w_per_m2)
    validation.require_non_negative("global_irradiance_w_per_m2", global_irradiance_w_per_m2)
    if diffuse_irradiance_w_per_m2 > global_irradiance_w_per_m2:
        raise errors.InputError(
            "bad_value",
            "diffuse_irradiance_w_per_m2 must not exceed global irradiance",
        )
    if global_irradiance_w_per_m2 == 0:
        return None
    return diffuse_irradiance_w_per_m2 * 10_000 // global_irradiance_w_per_m2


def effective_shading_loss_bp(
    direct_shade_bp: int,
    diffuse_fraction_bp: int,
) -> int:
    """True yield loss once unshaded diffuse light is accounted for.

    Shade blocks only the direct share of irradiance, so a fully
    shaded module under a diffuse sky loses far less than the
    geometric shade fraction suggests.  The division floors.
    """
    validation.require_bp("direct_shade_bp", direct_shade_bp)
    validation.require_bp("diffuse_fraction_bp", diffuse_fraction_bp)
    return direct_shade_bp * (10_000 - diffuse_fraction_bp) // 10_000
