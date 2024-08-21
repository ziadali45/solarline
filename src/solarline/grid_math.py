"""Grid connection arithmetic for export, loading and protection checks.

Power is watts (W), energy is watt-hours (Wh), voltage is millivolts
(mV), frequency is millihertz and ratios are basis points (bp, where
10_000 bp is 100%).  All arithmetic is exact integer arithmetic; where
a division cannot be exact the rounding direction is stated in the
function docstring.  A ratio whose denominator is absent returns
``None`` -- unknown -- rather than a fabricated zero.  Headroom
figures are signed: a negative value is a real breach of the limit,
not an error, so it is reported rather than clamped to zero.
"""

from __future__ import annotations

from math import isqrt

from solarline import validation
from solarline.errors import InputError

__all__ = [
    "anti_islanding_within_band",
    "connection_capacity_remaining_w",
    "curtailment_wh",
    "export_limit_headroom_w",
    "fault_level_headroom_a",
    "phase_imbalance_bp",
    "ramp_rate_w_per_minute",
    "ramp_rate_within_limit",
    "reactive_power_var",
    "transformer_loading_bp",
    "voltage_rise_mv",
]


def export_limit_headroom_w(export_limit_w: int, current_export_w: int) -> int:
    """Watts that may still be exported before the connection limit bites.

    The result is signed on purpose: a negative headroom is exactly
    the size of an export breach, which a clamped zero would hide
    from compliance reporting.
    """
    validation.require_non_negative("export_limit_w", export_limit_w)
    validation.require_non_negative("current_export_w", current_export_w)
    return export_limit_w - current_export_w


def curtailment_wh(
    available_w: int,
    export_limit_w: int,
    duration_minutes: int,
) -> int:
    """Energy spilled because generation exceeded the export limit.

    Only the excess above the limit is curtailed; generation at or
    below the limit spills nothing.  The minute-to-hour conversion
    floors, so a part watt-hour is never claimed as lost energy.
    """
    validation.require_non_negative("available_w", available_w)
    validation.require_non_negative("export_limit_w", export_limit_w)
    validation.require_non_negative("duration_minutes", duration_minutes)
    excess_w = available_w - export_limit_w
    if excess_w <= 0:
        return 0
    return excess_w * duration_minutes // 60


def phase_imbalance_bp(phase_a_w: int, phase_b_w: int, phase_c_w: int) -> int | None:
    """Spread between the heaviest and lightest phase, relative to the mean.

    Measuring against the mean phase load (rather than the total)
    matches how imbalance limits are usually written.  With no load
    on any phase there is nothing to judge, so the result is unknown.
    The division floors.
    """
    validation.require_non_negative("phase_a_w", phase_a_w)
    validation.require_non_negative("phase_b_w", phase_b_w)
    validation.require_non_negative("phase_c_w", phase_c_w)
    total_w = phase_a_w + phase_b_w + phase_c_w
    if total_w == 0:
        return None
    spread_w = max(phase_a_w, phase_b_w, phase_c_w)
    spread_w -= min(phase_a_w, phase_b_w, phase_c_w)
    # (max - min) / mean, with mean = total / 3, kept exact.
    return spread_w * 30_000 // total_w


def voltage_rise_mv(
    export_w: int,
    loop_impedance_milliohms: int,
    nominal_voltage_mv: int,
) -> int:
    """Estimate voltage rise at the connection point from exporting power.

    Uses the resistive approximation rise = power x impedance /
    voltage, which is the term that dominates on low-voltage feeders.
    The division floors, so the estimate never overstates the rise.
    """
    validation.require_non_negative("export_w", export_w)
    validation.require_non_negative("loop_impedance_milliohms", loop_impedance_milliohms)
    validation.require_positive("nominal_voltage_mv", nominal_voltage_mv)
    return export_w * loop_impedance_milliohms * 1_000 // nominal_voltage_mv


def transformer_loading_bp(load_va: int, rating_va: int) -> int | None:
    """Transformer load as a share of its nameplate rating, in bp.

    Loading above 10_000 bp is a genuine overload and is reported
    as such, never capped.  A zero rating means the nameplate is
    unknown, so the loading is unknown too.  The division floors.
    """
    validation.require_non_negative("load_va", load_va)
    validation.require_non_negative("rating_va", rating_va)
    if rating_va == 0:
        return None
    return load_va * 10_000 // rating_va


def reactive_power_var(active_power_w: int, power_factor_bp: int) -> int | None:
    """Reactive power implied by an active power and a power factor.

    Derived from Q = P x sqrt(1 - pf^2) / pf with an exact integer
    square root, flooring throughout.  A zero power factor with
    active power present has no finite answer, so it is unknown
    rather than a fabricated figure; unity power factor needs no
    reactive power at all.
    """
    validation.require_non_negative("active_power_w", active_power_w)
    validation.require_bp("power_factor_bp", power_factor_bp)
    if power_factor_bp == 0:
        return None
    reactive_ratio = isqrt(10_000 * 10_000 - power_factor_bp * power_factor_bp)
    return active_power_w * reactive_ratio // power_factor_bp


def fault_level_headroom_a(
    rated_fault_current_a: int,
    prospective_fault_current_a: int,
) -> int:
    """Margin between switchgear fault rating and prospective fault current.

    Signed like export headroom: a negative margin means the
    prospective fault current exceeds what the gear is rated to
    interrupt, which must stay visible rather than clamp to zero.
    """
    validation.require_non_negative("rated_fault_current_a", rated_fault_current_a)
    validation.require_non_negative("prospective_fault_current_a", prospective_fault_current_a)
    return rated_fault_current_a - prospective_fault_current_a


def connection_capacity_remaining_w(
    agreed_capacity_w: int,
    connected_capacity_w: int,
    reserved_capacity_w: int,
) -> int:
    """Capacity still free to connect under an agreed connection size.

    Reserved capacity for accepted-but-unbuilt connections counts
    against the agreement alongside what is already connected, so
    the same watts are never promised twice.  The result is signed:
    negative means the agreement is over-subscribed.
    """
    validation.require_non_negative("agreed_capacity_w", agreed_capacity_w)
    validation.require_non_negative("connected_capacity_w", connected_capacity_w)
    validation.require_non_negative("reserved_capacity_w", reserved_capacity_w)
    return agreed_capacity_w - connected_capacity_w - reserved_capacity_w


def ramp_rate_w_per_minute(
    start_w: int,
    end_w: int,
    duration_minutes: int,
) -> int | None:
    """Magnitude of an output change per minute, rounded up.

    Direction is discarded because ramp limits bind equally on the
    way up and the way down.  Rounding up keeps a compliance check
    from flattering a fast ramp.  A zero duration makes the rate
    unknown rather than infinite.
    """
    validation.require_non_negative("start_w", start_w)
    validation.require_non_negative("end_w", end_w)
    validation.require_non_negative("duration_minutes", duration_minutes)
    if duration_minutes == 0:
        return None
    change_w = abs(end_w - start_w)
    return -(-change_w // duration_minutes)


def ramp_rate_within_limit(
    start_w: int,
    end_w: int,
    duration_minutes: int,
    limit_w_per_minute: int,
) -> bool:
    """Whether an output change respects a per-minute ramp limit.

    The comparison is done on the whole change against the limit
    times the duration, avoiding any rounding in the rate itself.
    An instantaneous change over zero minutes breaches any finite
    limit unless nothing actually changed.
    """
    validation.require_non_negative("start_w", start_w)
    validation.require_non_negative("end_w", end_w)
    validation.require_non_negative("duration_minutes", duration_minutes)
    validation.require_non_negative("limit_w_per_minute", limit_w_per_minute)
    change_w = abs(end_w - start_w)
    return change_w <= limit_w_per_minute * duration_minutes


def anti_islanding_within_band(
    voltage_mv: int,
    min_voltage_mv: int,
    max_voltage_mv: int,
    frequency_millihertz: int,
    min_frequency_millihertz: int,
    max_frequency_millihertz: int,
) -> bool:
    """Whether voltage and frequency sit inside the anti-islanding band.

    Both quantities must be inside their inclusive trip thresholds
    for the inverter to stay connected; either one straying outside
    means the protection should trip.  An inverted band is a
    configuration error, not a measurement, so it is refused.
    """
    validation.require_non_negative("voltage_mv", voltage_mv)
    validation.require_non_negative("min_voltage_mv", min_voltage_mv)
    validation.require_non_negative("max_voltage_mv", max_voltage_mv)
    validation.require_non_negative("frequency_millihertz", frequency_millihertz)
    validation.require_non_negative("min_frequency_millihertz", min_frequency_millihertz)
    validation.require_non_negative("max_frequency_millihertz", max_frequency_millihertz)
    if min_voltage_mv > max_voltage_mv:
        raise InputError(
            "bad_value",
            "min_voltage_mv must not exceed max_voltage_mv",
        )
    if min_frequency_millihertz > max_frequency_millihertz:
        raise InputError(
            "bad_value",
            "min_frequency_millihertz must not exceed max_frequency_millihertz",
        )
    voltage_ok = min_voltage_mv <= voltage_mv <= max_voltage_mv
    frequency_ok = min_frequency_millihertz <= frequency_millihertz
    frequency_ok = frequency_ok and frequency_millihertz <= max_frequency_millihertz
    return voltage_ok and frequency_ok
