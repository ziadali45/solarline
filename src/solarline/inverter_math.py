"""Inverter operating arithmetic: clipping, windows and derating.

Power is integer watts, energy integer watt-hours, reactive power is
stated in tenths of a kilovar and shares in basis points where 10000
bp is the whole. Signed headroom and margin results keep their sign
so a deficit is visible instead of being clamped to zero. Inputs
outside their stated physical range raise a typed error.
"""

from __future__ import annotations

from itertools import pairwise
from math import isqrt

from solarline import errors, validation

_EFFICIENCY_CURVE: tuple[tuple[int, int], ...] = (
    (0, 0),
    (500, 8500),
    (1000, 9200),
    (2500, 9600),
    (5000, 9750),
    (7500, 9700),
    (10000, 9600),
)


def clipping_energy_wh(array_w: int, inverter_w: int, hours_x100: int, shape_bp: int) -> int:
    """Energy clipped when array output exceeds the inverter ceiling.

    Hours are stated in hundredths and the shape factor is the share
    of those hours spent at full excess, in basis points. An array at
    or below the inverter rating clips nothing under this model.
    """
    validation.require_positive("array_w", array_w)
    validation.require_positive("inverter_w", inverter_w)
    validation.require_non_negative("hours_x100", hours_x100)
    validation.require_bp("shape_bp", shape_bp)
    excess_w = array_w - inverter_w
    if excess_w <= 0:
        return 0
    return excess_w * hours_x100 * shape_bp // (100 * 10000)


def oversizing_headroom_w(inverter_w: int, array_w: int) -> int:
    """Watts of inverter rating left above the array, signed.

    A negative result means the array oversizes the inverter by that
    many watts; the sign is the information, so it is kept.
    """
    validation.require_positive("inverter_w", inverter_w)
    validation.require_positive("array_w", array_w)
    return inverter_w - array_w


def mppt_window_adequacy_bp(string_v: int, mppt_min_v: int, mppt_max_v: int) -> int:
    """Distance to the nearer MPPT edge as basis points of window width.

    A string centred in the window scores 5000 bp, one on an edge
    scores zero, and one outside the window scores negative basis
    points proportional to how far beyond the edge it sits.
    """
    validation.require_positive("string_v", string_v)
    validation.require_positive("mppt_min_v", mppt_min_v)
    validation.require_positive("mppt_max_v", mppt_max_v)
    if mppt_max_v <= mppt_min_v:
        raise errors.InputError("mppt_window_inverted", "mppt_max_v must exceed mppt_min_v")
    margin_v = min(string_v - mppt_min_v, mppt_max_v - string_v)
    return margin_v * 10000 // (mppt_max_v - mppt_min_v)


def start_voltage_margin_v(string_v: int, start_v: int) -> int:
    """Volts by which string voltage clears the inverter start voltage.

    The result is signed: a negative margin means the string would
    not wake the inverter at the stated conditions.
    """
    validation.require_positive("string_v", string_v)
    validation.require_positive("start_v", start_v)
    return string_v - start_v


def efficiency_at_load_bp(load_bp: int) -> int:
    """Conversion efficiency from the stated piecewise-linear curve.

    Load and efficiency are both basis points. Between the tabulated
    points efficiency is interpolated with integer floor division;
    the curve peaks at half load and falls toward full load.
    """
    validation.require_bp("load_bp", load_bp)
    for (low_load, low_eff), (high_load, high_eff) in pairwise(_EFFICIENCY_CURVE):
        if low_load <= load_bp <= high_load:
            span = high_load - low_load
            rise = (high_eff - low_eff) * (load_bp - low_load) // span
            return low_eff + rise
    raise errors.InputError("load_bp_out_of_curve", "load_bp is outside the efficiency curve")


def standby_consumption_wh(standby_w: int, hours: int) -> int:
    """Energy drawn while idling, over a whole number of hours.

    Standby draw is whole watts; fractional-watt nameplates should be
    stated through the night tare helper in tenths of an hour instead.
    """
    validation.require_non_negative("standby_w", standby_w)
    validation.require_non_negative("hours", hours)
    return standby_w * hours


def night_tare_wh(tare_w: int, night_hours_x10: int) -> int:
    """Overnight self-consumption with night length in tenths of an hour.

    The tare is the constant draw the inverter keeps from the grid or
    battery while producing nothing, so the product is pure loss.
    """
    validation.require_non_negative("tare_w", tare_w)
    validation.require_non_negative("night_hours_x10", night_hours_x10)
    return tare_w * night_hours_x10 // 10


def fan_derated_output_w(
    rated_w: int, ambient_c: int, derate_start_c: int, coeff_bp_per_c: int
) -> int:
    """Output ceiling after fan-limited thermal derating above a threshold.

    Each degree above the start temperature removes the stated basis
    points of rating. A derating that would erase output is refused
    rather than reported as a usable zero-watt inverter.
    """
    validation.require_positive("rated_w", rated_w)
    if ambient_c < -40 or ambient_c > 100:
        raise errors.InputError("ambient_c_out_of_range", "ambient_c must lie between -40 and 100")
    validation.require_non_negative("derate_start_c", derate_start_c)
    validation.require_non_negative("coeff_bp_per_c", coeff_bp_per_c)
    excess_c = ambient_c - derate_start_c
    if excess_c <= 0:
        return rated_w
    factor_bp = 10000 - coeff_bp_per_c * excess_c
    if factor_bp <= 0:
        raise errors.InputError("derating_erases_output", "fan derating leaves no output")
    return rated_w * factor_bp // 10000


def reactive_power_kvar_x10(apparent_kva_x10: int, active_kw_x10: int) -> int:
    """Reactive capability left inside the apparent-power triangle.

    Both legs are tenths of a kilovolt-ampere or kilowatt; the result
    is tenths of a kilovar from the integer square root of the
    difference of squares, floored so capability is not overstated.
    """
    validation.require_non_negative("apparent_kva_x10", apparent_kva_x10)
    validation.require_non_negative("active_kw_x10", active_kw_x10)
    if active_kw_x10 > apparent_kva_x10:
        raise errors.InputError("active_exceeds_apparent", "active power exceeds apparent power")
    return isqrt(apparent_kva_x10**2 - active_kw_x10**2)


def power_factor_correction_kvar_x10(
    active_kw_x10: int, current_pf_bp: int, target_pf_bp: int
) -> int:
    """Capacitor kilovars needed to lift power factor to the target.

    The tangent of each power-factor angle is computed at ten-thousand
    scale with an integer square root, and the correction is the
    active power times the fall in tangent. Correcting downward to a
    worse target is refused instead of returning a negative bank.
    """
    validation.require_non_negative("active_kw_x10", active_kw_x10)
    validation.require_positive("current_pf_bp", current_pf_bp)
    validation.require_bp("current_pf_bp", current_pf_bp)
    validation.require_positive("target_pf_bp", target_pf_bp)
    validation.require_bp("target_pf_bp", target_pf_bp)
    if target_pf_bp < current_pf_bp:
        raise errors.InputError("target_pf_below_current", "target power factor is below current")

    def tangent_x10000(pf_bp: int) -> int:
        return isqrt(10000**2 - pf_bp**2) * 10000 // pf_bp

    fall = tangent_x10000(current_pf_bp) - tangent_x10000(target_pf_bp)
    return active_kw_x10 * fall // 10000


def export_limit_headroom_w(limit_w: int, current_export_w: int) -> int:
    """Watts of export still permitted under the grid limit, signed.

    A negative result means export already exceeds the limit by that
    many watts and curtailment, not headroom, is the next action.
    """
    validation.require_positive("limit_w", limit_w)
    validation.require_non_negative("current_export_w", current_export_w)
    return limit_w - current_export_w


def firmware_update_downtime_minutes(
    image_mb: int, throughput_mb_per_min: int, restart_minutes: int
) -> int:
    """Minutes offline to transfer a firmware image and restart.

    Transfer time rounds up to whole minutes because a part minute of
    flashing is still a minute the inverter is not producing.
    """
    validation.require_positive("image_mb", image_mb)
    validation.require_positive("throughput_mb_per_min", throughput_mb_per_min)
    validation.require_non_negative("restart_minutes", restart_minutes)
    transfer_minutes = -(-image_mb // throughput_mb_per_min)
    return transfer_minutes + restart_minutes
