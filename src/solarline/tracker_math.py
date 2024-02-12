"""Single-axis tracker arithmetic for rotation, stow and drive energy.

Angles are signed millidegrees (60_000 is 60 degrees east or west of
horizontal, the sign giving the side), ratios are basis points (bp,
10_000 bp is 100%), lengths are millimetres, wind speed is
millimetres per second, power is watts and energy is watt-hours.
All arithmetic is exact integer arithmetic and each division states
its rounding direction.  Inputs outside the band a model covers are
refused with a typed error, never silently clamped or corrected;
the one physical saturation, a tracker driven to its stow angle, is
the explicit subject of its function rather than a correction.

The functions compose into a tracker's daily story: the usable
range bounds the commanded angle, backtracking trims that angle
at low sun so rows do not shade each other, the wind threshold
overrides tracking entirely when a gust front arrives, and the
motor energy and tracking gain close the account by weighing
what the drives consume against what following the sun earns.
"""

from __future__ import annotations

from solarline import validation
from solarline.errors import InputError

__all__ = [
    "backtracking_angle_millidegrees",
    "motor_energy_wh",
    "row_pitch_mm",
    "tracker_gain_wh",
    "usable_rotation_range_millidegrees",
    "wind_stow_angle_millidegrees",
]

# A single-axis row cannot usefully rotate past vertical, and real
# drives stop well short of it; 90 degrees bounds every angle here.
_MAX_ROTATION_MILLIDEGREES = 90_000

# Tracking gain over a fixed array beyond 50% is not credible for a
# single horizontal axis, so a larger claim is refused as bad input.
_MAX_TRACKER_GAIN_BP = 5_000


def usable_rotation_range_millidegrees(
    mechanical_limit_millidegrees: int,
    safety_margin_millidegrees: int,
) -> int:
    """Total east-to-west travel left after the safety margin.

    The mechanical limit is the one-sided rotation the drive can
    reach; reserving the margin at each end leaves twice the
    remaining one-sided angle as the usable range.  A margin that
    consumes the whole limit leaves no travel at all, which is a
    contradiction in the specification and is refused.

    A drive limited to 60_000 millidegrees each way with a
    5_000 millidegree margin at each end therefore offers
    110_000 millidegrees of travel, and the margin is where
    limit switches and mechanical end stops live.
    """
    validation.require_range(
        "mechanical_limit_millidegrees",
        mechanical_limit_millidegrees,
        1,
        _MAX_ROTATION_MILLIDEGREES,
    )
    validation.require_non_negative("safety_margin_millidegrees", safety_margin_millidegrees)
    if safety_margin_millidegrees >= mechanical_limit_millidegrees:
        raise InputError(
            "bad_value",
            "safety_margin_millidegrees must be below mechanical_limit_millidegrees",
        )
    return 2 * (mechanical_limit_millidegrees - safety_margin_millidegrees)


def backtracking_angle_millidegrees(
    ideal_angle_millidegrees: int,
    ground_coverage_bp: int,
) -> int:
    """Shade-avoiding rotation reduced from the ideal sun angle.

    At low sun a row rotated to the ideal angle shades its neighbour;
    backtracking rotates it back toward horizontal.  This linear
    model reduces the magnitude by half the ground coverage ratio:
    rows covering half the ground (5_000 bp) give up a quarter of
    the ideal angle.  The sign is preserved, the reduction is
    floored, and zero coverage returns the ideal angle unchanged.

    Dense layouts backtrack hardest because their rows stand
    closest together; a sparse layout at 2_000 bp coverage gives
    up only a tenth of the ideal angle, which is why ground
    coverage and backtracking loss are traded against each
    other when a field is laid out.
    """
    validation.require_range(
        "ideal_angle_millidegrees",
        ideal_angle_millidegrees,
        -_MAX_ROTATION_MILLIDEGREES,
        _MAX_ROTATION_MILLIDEGREES,
    )
    validation.require_bp("ground_coverage_bp", ground_coverage_bp)
    magnitude = abs(ideal_angle_millidegrees)
    reduction = magnitude * ground_coverage_bp // 20_000
    reduced = magnitude - reduction
    return -reduced if ideal_angle_millidegrees < 0 else reduced


def wind_stow_angle_millidegrees(
    wind_speed_mm_per_s: int,
    stow_threshold_mm_per_s: int,
    tracking_angle_millidegrees: int,
    stow_angle_millidegrees: int,
) -> int:
    """Angle to command: the stow angle at or above the threshold.

    The threshold is inclusive, so a gust reading exactly at the
    rated limit already stows the row; one millimetre per second
    below it the row keeps tracking.  Both candidate angles must be
    reachable rotations, checked before the wind decides between
    them, so an impossible stow angle is refused even on a calm day.

    Stow angles are usually shallow, near horizontal, so wind
    load on the row is smallest exactly when the wind is worst;
    the energy lost while stowed is a yield-model question, and
    this function answers only which angle to command now.
    """
    validation.require_non_negative("wind_speed_mm_per_s", wind_speed_mm_per_s)
    validation.require_positive("stow_threshold_mm_per_s", stow_threshold_mm_per_s)
    validation.require_range(
        "tracking_angle_millidegrees",
        tracking_angle_millidegrees,
        -_MAX_ROTATION_MILLIDEGREES,
        _MAX_ROTATION_MILLIDEGREES,
    )
    validation.require_range(
        "stow_angle_millidegrees",
        stow_angle_millidegrees,
        -_MAX_ROTATION_MILLIDEGREES,
        _MAX_ROTATION_MILLIDEGREES,
    )
    if wind_speed_mm_per_s >= stow_threshold_mm_per_s:
        return stow_angle_millidegrees
    return tracking_angle_millidegrees


def motor_energy_wh(
    motor_watts: int,
    moves_per_day: int,
    seconds_per_move: int,
    days: int,
) -> int:
    """Drive energy over a period, in watt-hours, rounded up.

    Each move draws the motor rating for its duration; watt-seconds
    convert to watt-hours over 3_600.  The result is rounded up so a
    parasitic-load budget never understates what the drives consume,
    and a tracker that never moves honestly reports zero.

    A 50 watt drive making 96 ten-second moves a day for a year
    consumes 4_867 watt-hours, a parasitic load the array must
    earn back before tracking shows any net gain, which is why
    move counts are a design choice and not a free good.
    """
    validation.require_positive("motor_watts", motor_watts)
    validation.require_non_negative("moves_per_day", moves_per_day)
    validation.require_positive("seconds_per_move", seconds_per_move)
    validation.require_positive("days", days)
    watt_seconds = motor_watts * moves_per_day * seconds_per_move * days
    return validation.ceil_div(watt_seconds, 3_600)


def tracker_gain_wh(fixed_yield_wh: int, gain_bp: int) -> int:
    """Extra energy tracking adds over the fixed-array yield.

    The gain is stated against the fixed yield, so 2_500 bp on a
    400_000 Wh fixed array adds 100_000 Wh.  The product is floored:
    a fractional watt-hour of promised gain is not claimed.  Gains
    above the credible single-axis ceiling are refused.

    The gain is gross, before the motor energy above is netted
    off and before backtracking and stow hours are accounted;
    callers composing a yield model subtract those explicitly
    rather than expecting this figure to hide them.
    """
    validation.require_non_negative("fixed_yield_wh", fixed_yield_wh)
    validation.require_bp("gain_bp", gain_bp, _MAX_TRACKER_GAIN_BP)
    return fixed_yield_wh * gain_bp // 10_000


def row_pitch_mm(collector_width_mm: int, ground_coverage_bp: int) -> int:
    """Centre-to-centre row spacing implied by ground coverage.

    Ground coverage is collector width over pitch, so the pitch is
    the width scaled by 10_000 over the coverage in bp.  The result
    is rounded up: spacing rows a millimetre tighter than the stated
    coverage would shade more than the design allows.  Zero coverage
    would mean infinite pitch and is refused as non-positive.

    Pitch is the lever that sets ground coverage, and through it
    both the backtracking loss and the land cost per watt: a
    2_000 millimetre collector at 5_000 bp coverage stands its
    rows 4_000 millimetres apart, centre to centre.
    """
    validation.require_positive("collector_width_mm", collector_width_mm)
    validation.require_bp("ground_coverage_bp", ground_coverage_bp)
    validation.require_positive("ground_coverage_bp", ground_coverage_bp)
    return validation.ceil_div(collector_width_mm * 10_000, ground_coverage_bp)
