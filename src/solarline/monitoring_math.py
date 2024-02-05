"""Plant monitoring arithmetic: gaps, drift, completeness, alerts.

A solar plant is only as well run as its telemetry.  Inverters
and weather stations report on a fixed interval, and everything
downstream -- performance guarantees, fault detection, the
morning report -- quietly assumes those readings arrived, mean
what they claim, and cross alert thresholds cleanly.  This
module is the arithmetic that checks those assumptions: how
much of a period is missing and how much energy that silence
hides, how far a sensor has drifted from its reference and what
its readings correct to, how complete a data set is against
what was expected, and whether an alert should be active given
where the signal sits inside its hysteresis band.  Transport,
storage and notification belong to the system calling it.

Units are exact integers throughout.  Power is watts, energy is
watt-hours, time is whole minutes, counts are whole readings,
and shares or rates are basis points (bp, where 10_000 bp is
100%).  Signed results stay signed where the sign carries the
meaning: a sensor drift below zero reads low, and correcting
for it raises the reading, so neither is flattened to an
absolute value.  A completeness share whose denominator is
absent returns ``None`` -- unknown -- rather than a fabricated
zero or a flattering 100%, because a period that expected no
readings says nothing about data quality either way.

Rounding follows the question being asked.  Shares floor, so
completeness is never overstated by integer division.  The
energy hidden in a telemetry gap rounds up, because the
estimate exists to size what might have been missed.  Drift
floors toward negative infinity, consistently for both signs,
so a drift series does not change its rounding behaviour as it
crosses zero.  Impossible combinations -- more readings
received than the period offered, an interval that does not
divide the period, a drift of minus 100% -- are refused with a
typed ``InputError`` carrying a stable code, never clamped
into a plausible-looking answer.

The functions compose into the usual morning check: gap
minutes and completeness say whether the data can be trusted,
the energy gap bounds what the missing intervals hide, drift
and its correction say whether the surviving readings mean
what they claim, and the hysteresis state machine turns a
noisy signal into an alert an operator can act on once.
"""

from __future__ import annotations

from solarline import validation
from solarline.errors import InputError

__all__ = [
    "alert_state",
    "data_completeness_bp",
    "drift_corrected_watts",
    "sensor_drift_bp",
    "telemetry_energy_gap_wh",
    "telemetry_gap_minutes",
]

_FULL_BP = 10_000
_MINUTES_PER_HOUR = 60
# A sensor claiming to read more than ten times its reference,
# or under a tenth of it, is broken, not drifting.
_MIN_DRIFT_BP = -9_000
_MAX_DRIFT_BP = 90_000


def telemetry_gap_minutes(
    period_minutes: int,
    interval_minutes: int,
    readings_received: int,
) -> int:
    """Minutes of a period with no telemetry, from the reading count.

    Readings are expected once per interval, so the period
    offers period / interval slots; every slot without a
    reading is a gap of one interval, and the total is the
    missing count times the interval.  An interval that does
    not divide the period evenly means the schedule and the
    period were stated inconsistently, and more readings than
    slots means duplicates or a wrong interval -- both are
    refused rather than averaged away, because either one
    invalidates every completeness figure built on the count.
    """
    validation.require_positive("period_minutes", period_minutes)
    validation.require_positive("interval_minutes", interval_minutes)
    validation.require_non_negative("readings_received", readings_received)
    if period_minutes % interval_minutes != 0:
        raise InputError("bad_value", "interval_minutes must divide period_minutes evenly")
    expected_readings = period_minutes // interval_minutes
    if readings_received > expected_readings:
        raise InputError("bad_value", "readings_received must not exceed the expected readings")
    return (expected_readings - readings_received) * interval_minutes


def telemetry_energy_gap_wh(
    missing_readings: int,
    interval_minutes: int,
    average_power_watts: int,
) -> int:
    """Energy produced during a telemetry gap, estimated in Wh.

    The gap hides production, and reports that treat missing
    intervals as zero generation understate the plant.  This
    estimate prices the silence at the average power the plant
    was making around it: missing intervals times interval
    length times average watts, over the minutes in an hour.
    It rounds up to the next watt-hour, because the figure
    exists to bound what the gap might contain, and rounding
    it down would shrink exactly the uncertainty it reports.
    """
    validation.require_non_negative("missing_readings", missing_readings)
    validation.require_positive("interval_minutes", interval_minutes)
    validation.require_non_negative("average_power_watts", average_power_watts)
    numerator = missing_readings * interval_minutes * average_power_watts
    return validation.ceil_div(numerator, _MINUTES_PER_HOUR)


def data_completeness_bp(readings_received: int, readings_expected: int) -> int | None:
    """Share of expected readings actually received, in bp.

    Completeness is judged against what the schedule promised,
    not against the best day the plant ever had, so the
    denominator is the expected count for the period.  The
    share floors: 9_999 bp of a guarantee threshold is not
    10_000 bp, and integer division must not promote it.  A
    period expecting no readings returns ``None`` -- unknown
    completeness -- while receiving more than expected is a
    contradiction in the counts and is refused.
    """
    return validation.ratio_bp(
        "readings_received", readings_received, "readings_expected", readings_expected
    )


def sensor_drift_bp(measured_watts: int, reference_watts: int) -> int:
    """Signed drift of a sensor against its reference, in bp.

    Drift is the measured value's distance from the reference
    as bp of the reference: positive reads high, negative
    reads low, and the sign is the whole point, since the
    correction runs the other way.  The division floors toward
    negative infinity for both signs, so a sensor wandering
    across zero drift is measured with one consistent rule
    rather than a rounding change at the crossing.  A zero
    reference is refused: drift against nothing is undefined,
    not zero.
    """
    validation.require_non_negative("measured_watts", measured_watts)
    validation.require_positive("reference_watts", reference_watts)
    return (measured_watts - reference_watts) * _FULL_BP // reference_watts


def drift_corrected_watts(measured_watts: int, drift_bp: int) -> int:
    """A reading corrected back through its sensor's drift, in watts.

    If a sensor reads high by the stated drift, the true value
    is the reading divided by one plus the drift; a sensor
    reading low corrects upward by the same formula.  The
    result floors, so corrected production is never overstated.
    Drift is bounded to the band a drifting sensor can occupy:
    at minus 10_000 bp the sensor reads zero whatever the
    plant does and no correction can recover the truth, and
    beyond plus 90_000 bp -- ten times the reference -- the
    device is faulty, not drifted.  Both are refused.
    """
    validation.require_non_negative("measured_watts", measured_watts)
    validation.require_range("drift_bp", drift_bp, _MIN_DRIFT_BP, _MAX_DRIFT_BP)
    return measured_watts * _FULL_BP // (_FULL_BP + drift_bp)


def alert_state(
    value_watts: int,
    trigger_watts: int,
    hysteresis_bp: int,
    was_active: int,
) -> int:
    """Whether an alert is active now, with threshold hysteresis.

    An alert that triggers and clears at the same value flaps
    on every passing cloud, so the clear level sits below the
    trigger by the hysteresis band in bp of the trigger: at or
    above the trigger the alert activates, at or below the
    clear level it releases, and between the two it keeps
    whatever state it had -- which is why the previous state
    is an input, stated as 1 or 0.  A band of zero is allowed
    and means a plain threshold; a band above 10_000 bp would
    put the clear level below zero watts and is refused.
    """
    validation.require_non_negative("value_watts", value_watts)
    validation.require_positive("trigger_watts", trigger_watts)
    validation.require_bp("hysteresis_bp", hysteresis_bp)
    validation.require_range("was_active", was_active, 0, 1)
    clear_watts = trigger_watts * (_FULL_BP - hysteresis_bp) // _FULL_BP
    if value_watts >= trigger_watts:
        return 1
    if value_watts <= clear_watts:
        return 0
    return was_active
