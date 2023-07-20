"""Telemetry quality arithmetic for monitored solar PV plants.

Ratios are integer basis points (bp, 10_000 bp is 100%), power is watts
and energy is watt-hours.  A ratio whose denominator is absent returns
``None`` -- unknown -- rather than a fabricated zero.  Out-of-range
inputs are refused with :class:`InputError`, never clamped.
"""

from collections.abc import Sequence

from solarline.errors import InputError
from solarline.validation import require_non_negative, require_positive

__all__ = [
    "aggregated_interval_energy_wh",
    "alarm_threshold_hysteresis",
    "clock_skew_is_adequate",
    "communications_uptime_bp",
    "data_logger_buffer_days",
    "heartbeat_missed_count",
    "meter_accuracy_error_wh",
    "outlier_deviation_bp",
    "sample_completeness_bp",
    "sensor_drift_bp",
    "stale_reading_age_minutes",
    "telemetry_gap_minutes",
]


def _require_bp(field: str, value: int) -> None:
    """Refuse a basis-point figure outside the zero-to-total band."""
    require_non_negative(field, value)
    if value > 10_000:
        raise InputError("bad_value", f"{field} must not exceed 10000 bp")


def _ratio_bp(
    numerator_field: str,
    numerator: int,
    denominator_field: str,
    denominator: int,
) -> int | None:
    """Form a bp share of a total, or unknown when the total is absent."""
    require_non_negative(numerator_field, numerator)
    require_non_negative(denominator_field, denominator)
    if numerator > denominator:
        raise InputError(
            "bad_value",
            f"{numerator_field} must not exceed {denominator_field}",
        )
    if denominator == 0:
        return None
    return numerator * 10_000 // denominator


def telemetry_gap_minutes(expected_interval_minutes: int, intervals_missing: int) -> int:
    """Length of a telemetry hole counted in whole reporting intervals.

    The schedule defines the gap, so a logger silent for three missed
    quarter-hour slots has a forty-five minute hole regardless of when
    the next reading eventually lands.
    """
    require_positive("expected_interval_minutes", expected_interval_minutes)
    require_non_negative("intervals_missing", intervals_missing)
    return expected_interval_minutes * intervals_missing


def sample_completeness_bp(received_samples: int, expected_samples: int) -> int | None:
    """Share of scheduled samples that actually arrived at the platform.

    Extra samples beyond the schedule are refused rather than counted,
    because they signal a duplicated feed rather than better coverage.
    """
    return _ratio_bp(
        "received_samples",
        received_samples,
        "expected_samples",
        expected_samples,
    )


def sensor_drift_bp(measured_value: int, reference_value: int) -> int | None:
    """Signed drift of a sensor reading against its reference, in bp.

    Positive means the sensor reads high.  The magnitude is truncated
    toward zero so a small negative drift is not exaggerated by floor
    division, and a zero reference makes the drift unknown.
    """
    require_non_negative("measured_value", measured_value)
    require_non_negative("reference_value", reference_value)
    if reference_value == 0:
        return None
    difference = measured_value - reference_value
    magnitude_bp = abs(difference) * 10_000 // reference_value
    if difference < 0:
        return -magnitude_bp
    return magnitude_bp


def alarm_threshold_hysteresis(trigger_value: int, hysteresis_bp: int) -> int:
    """Clearing threshold sitting below an alarm trigger by the hysteresis.

    The dead band stops an alarm flapping when a reading hovers on the
    trigger; the clear level is the trigger scaled down by the bp band.
    """
    require_non_negative("trigger_value", trigger_value)
    _require_bp("hysteresis_bp", hysteresis_bp)
    return trigger_value * (10_000 - hysteresis_bp) // 10_000


def data_logger_buffer_days(buffer_capacity_samples: int, samples_per_day: int) -> int | None:
    """Whole days a data logger can buffer before its store wraps round.

    Only complete days count, since a partial final day still loses the
    oldest readings once the ring buffer overwrites them.
    """
    require_non_negative("buffer_capacity_samples", buffer_capacity_samples)
    require_non_negative("samples_per_day", samples_per_day)
    if samples_per_day == 0:
        return None
    return buffer_capacity_samples // samples_per_day


def communications_uptime_bp(online_minutes: int, total_minutes: int) -> int | None:
    """Share of the period the plant communications link was reachable.

    Measured against the whole period, not against attempted polls, so
    a link that is never tried cannot report perfect uptime.
    """
    return _ratio_bp("online_minutes", online_minutes, "total_minutes", total_minutes)


def stale_reading_age_minutes(now_epoch_minutes: int, last_reading_epoch_minutes: int) -> int:
    """Age of the freshest reading, refusing timestamps from the future.

    A last-reading time ahead of now means a skewed device clock, which
    is reported as bad input instead of a negative age.
    """
    require_non_negative("now_epoch_minutes", now_epoch_minutes)
    require_non_negative("last_reading_epoch_minutes", last_reading_epoch_minutes)
    if last_reading_epoch_minutes > now_epoch_minutes:
        raise InputError(
            "bad_value",
            "last_reading_epoch_minutes must not be after now_epoch_minutes",
        )
    return now_epoch_minutes - last_reading_epoch_minutes


def outlier_deviation_bp(reading_value: int, median_value: int) -> int | None:
    """Unsigned distance of a reading from the fleet median, in bp.

    Direction is deliberately discarded: an outlier screen cares how
    far a string sits from its peers, not which side it fell on.  A
    zero median leaves the deviation undefined rather than infinite.
    """
    require_non_negative("reading_value", reading_value)
    require_non_negative("median_value", median_value)
    if median_value == 0:
        return None
    return abs(reading_value - median_value) * 10_000 // median_value


def aggregated_interval_energy_wh(intervals: Sequence[tuple[int, int]]) -> int:
    """Energy summed over (power watts, minutes) telemetry intervals.

    Watt-minutes are accumulated exactly and divided by sixty once at
    the end, so short intervals do not each lose a fractional watt-hour
    to premature rounding.
    """
    if not intervals:
        raise InputError("bad_value", "intervals must not be empty")
    watt_minutes = 0
    for power_w, minutes in intervals:
        require_non_negative("power_w", power_w)
        require_non_negative("minutes", minutes)
        watt_minutes += power_w * minutes
    return watt_minutes // 60


def meter_accuracy_error_wh(measured_wh: int, reference_wh: int) -> int:
    """Signed metering error against a reference meter, in watt-hours.

    Positive means the revenue meter over-registers.  The sign is kept
    because a persistent bias in either direction is a billing fault.
    """
    require_non_negative("measured_wh", measured_wh)
    require_non_negative("reference_wh", reference_wh)
    return measured_wh - reference_wh


def clock_skew_is_adequate(
    device_epoch_seconds: int,
    reference_epoch_seconds: int,
    tolerance_seconds: int,
) -> bool:
    """Whether a device clock sits within tolerance of the reference.

    The boundary itself passes: skew exactly equal to the tolerance is
    still adequate for interval alignment.
    """
    require_non_negative("device_epoch_seconds", device_epoch_seconds)
    require_non_negative("reference_epoch_seconds", reference_epoch_seconds)
    require_non_negative("tolerance_seconds", tolerance_seconds)
    return abs(device_epoch_seconds - reference_epoch_seconds) <= tolerance_seconds


def heartbeat_missed_count(elapsed_seconds: int, heartbeat_interval_seconds: int) -> int:
    """Whole heartbeat intervals elapsed without a sign of life.

    Only complete intervals count as missed; a device part-way through
    its current interval is late, not yet missing.
    """
    require_non_negative("elapsed_seconds", elapsed_seconds)
    require_positive("heartbeat_interval_seconds", heartbeat_interval_seconds)
    return elapsed_seconds // heartbeat_interval_seconds
