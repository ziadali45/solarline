"""Electrical sizing: strings, voltage windows and cable losses.

Voltages are integer millivolts and currents integer milliamps where
panel datasheets demand it; whole volts and amps elsewhere. A string
that would exceed the inverter limit is refused by the caller using
these figures, never silently shortened.
"""

from __future__ import annotations

from solarline.errors import InputError
from solarline.validation import require_non_negative, require_positive


def string_voc_mv(panel_voc_mv: int, panels_in_series: int) -> int:
    require_positive("panel_voc_mv", panel_voc_mv)
    require_positive("panels_in_series", panels_in_series)
    return panel_voc_mv * panels_in_series


def cold_voc_mv(voc_mv: int, temp_coeff_bp_per_c: int, delta_c: int) -> int:
    """Open-circuit voltage rises as temperature falls below rating."""
    require_positive("voc_mv", voc_mv)
    require_non_negative("temp_coeff_bp_per_c", temp_coeff_bp_per_c)
    if delta_c < 0:
        raise InputError("negative_delta_c", "delta_c is degrees below rating")
    return voc_mv * (10000 + temp_coeff_bp_per_c * delta_c) // 10000


def max_series_panels(inverter_max_dc_v: int, panel_voc_mv: int) -> int:
    """Most panels in series before cold Voc could exceed the limit."""
    require_positive("inverter_max_dc_v", inverter_max_dc_v)
    require_positive("panel_voc_mv", panel_voc_mv)
    return inverter_max_dc_v * 1000 // panel_voc_mv


def parallel_isc_ma(panel_isc_ma: int, strings: int) -> int:
    require_positive("panel_isc_ma", panel_isc_ma)
    require_positive("strings", strings)
    return panel_isc_ma * strings


def dc_ac_ratio_bp(array_w: int, inverter_rated_w: int) -> int:
    """Oversizing ratio of array to inverter, in basis points."""
    require_positive("array_w", array_w)
    require_positive("inverter_rated_w", inverter_rated_w)
    return array_w * 10000 // inverter_rated_w


def cable_loss_bp(length_m: int, current_a: int, resistance_mohm_per_m: int, voltage_v: int) -> int:
    """Resistive drop as basis points of system voltage (round trip)."""
    require_non_negative("length_m", length_m)
    require_non_negative("current_a", current_a)
    require_non_negative("resistance_mohm_per_m", resistance_mohm_per_m)
    require_positive("voltage_v", voltage_v)
    drop_mv = 2 * length_m * current_a * resistance_mohm_per_m
    return drop_mv * 10000 // (voltage_v * 1000)


def fuse_rating_a(isc_ma: int, factor_bp: int) -> int:
    """Next whole amp above Isc times the stated safety factor."""
    require_positive("isc_ma", isc_ma)
    require_positive("factor_bp", factor_bp)
    needed_ma = isc_ma * factor_bp // 10000
    return -(-needed_ma // 1000)


def clipping_loss_wh(array_w: int, inverter_rated_w: int, peak_sun_hours_x100: int) -> int:
    """Crude daily clipping estimate when the array oversizes the inverter."""
    require_positive("array_w", array_w)
    require_positive("inverter_rated_w", inverter_rated_w)
    require_non_negative("peak_sun_hours_x100", peak_sun_hours_x100)
    excess_w = max(0, array_w - inverter_rated_w)
    return excess_w * peak_sun_hours_x100 // 100
