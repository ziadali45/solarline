"""Revenue metering arithmetic in exact integer units.

Energy is watt-hours, currents are whole amps, pulse constants are
pulses per kilowatt-hour and shares or errors are basis points (bp,
10_000 bp is 100%).  Errors, drifts and differences stay signed: a
meter reading high is a different fault from one reading low, and
the sign is what tells the technician which.  A ratio whose
denominator is absent returns ``None`` -- unknown -- rather than a
fabricated zero, and impossible combinations are refused, never
clamped back into range.

The models are deliberately plain: a current transformer scales by
its turns ratio, a dial register wraps at its maximum, losses
compound on the energy that survives each stage, and a check meter
is judged against the main meter symmetrically because neither is
the reference.  Anything a settlement run would need beyond that --
tariffs, time-of-use splits, estimation profiles -- belongs to the
billing layer, not to the arithmetic that feeds it.
"""

from __future__ import annotations

# Shared guards keep refusal codes identical across the package.
from solarline import errors, validation

__all__ = [
    "billing_determinant_wh",
    "check_meter_deviation_bp",
    "ct_ratio_corrected_wh",
    "estimated_read_share_bp",
    "interval_completeness_bp",
    "loss_adjustment_factor_bp",
    "meter_drift_bp_per_year",
    "meter_error_bp",
    "net_export_wh",
    "pulse_constant_energy_wh",
    "reconciliation_difference_wh",
    "register_rollover_energy_wh",
]

# Accuracy tests beyond half of full scale describe a broken meter,
# not a drifting one, so signed errors are refused past this band.
_MAX_ERROR_BP = 5_000
_MAX_MULTIPLIER = 10_000


def _require_error_bp(field: str, value: int) -> int:
    """Refuse a signed meter error outside the plausible drift band."""
    return validation.require_range(field, value, -_MAX_ERROR_BP, _MAX_ERROR_BP)


def meter_error_bp(measured_wh: int, true_wh: int) -> int | None:
    """Signed registration error against a reference quantity.

    Positive over-registers and over-bills; with no reference energy
    and none measured the error is unknown, not perfect.
    """
    validation.require_non_negative("measured_wh", measured_wh)
    validation.require_non_negative("true_wh", true_wh)
    if true_wh == 0:
        if measured_wh > 0:
            raise errors.InputError(
                "bad_value", "measured_wh given without true_wh to judge it against"
            )
        return None
    return (measured_wh - true_wh) * validation.FULL_BP // true_wh


def ct_ratio_corrected_wh(registered_wh: int, ct_primary_a: int, ct_secondary_a: int) -> int:
    """Energy scaled from the metered secondary back to the primary.

    A 400/5 current transformer multiplies every registered
    watt-hour by eighty before it reaches a bill.
    """
    validation.require_non_negative("registered_wh", registered_wh)
    validation.require_positive("ct_primary_a", ct_primary_a)
    validation.require_positive("ct_secondary_a", ct_secondary_a)
    if ct_primary_a < ct_secondary_a:
        raise errors.InputError("bad_value", "ct_primary_a must not be below ct_secondary_a")
    return registered_wh * ct_primary_a // ct_secondary_a


def register_rollover_energy_wh(start_wh: int, end_wh: int, register_max_wh: int) -> int:
    """Energy between two dial readings, wrapping past the maximum.

    The register counts 0 through its maximum inclusive, so the
    modulus is one more than the largest reading it can show.
    """
    validation.require_positive("register_max_wh", register_max_wh)
    validation.require_range("start_wh", start_wh, 0, register_max_wh)
    validation.require_range("end_wh", end_wh, 0, register_max_wh)
    return (end_wh - start_wh) % (register_max_wh + 1)


def interval_completeness_bp(received_intervals: int, expected_intervals: int) -> int | None:
    """Share of expected metering intervals actually delivered.

    A period expecting no intervals has unknown completeness; more
    intervals than the period holds is a contradiction.
    """
    return validation.ratio_bp(
        "received_intervals", received_intervals, "expected_intervals", expected_intervals
    )


def estimated_read_share_bp(estimated_energy_wh: int, total_energy_wh: int) -> int | None:
    """Share of billed energy that rests on estimated reads.

    Settlement quality degrades with this share even when interval
    counts look complete, so it is tracked on energy, not reads.
    """
    return validation.ratio_bp(
        "estimated_energy_wh",
        estimated_energy_wh,
        "total_energy_wh",
        total_energy_wh,
    )


def reconciliation_difference_wh(metered_wh: int, submetered_wh: int, loss_bp: int) -> int:
    """Signed gap between the incomer, less losses, and the sub-meters.

    Positive means energy arrived that no sub-meter accounts for:
    unmetered load, theft or a failing sub-meter, in that order.
    """
    validation.require_non_negative("metered_wh", metered_wh)
    validation.require_non_negative("submetered_wh", submetered_wh)
    validation.require_bp("loss_bp", loss_bp)
    return metered_wh * (validation.FULL_BP - loss_bp) // validation.FULL_BP - submetered_wh


def net_export_wh(export_wh: int, import_wh: int) -> int:
    """Signed net position: positive exports, negative imports.

    Gross flows are billed separately on most tariffs, but the net
    is what the connection agreement and imbalance exposure see.
    """
    validation.require_non_negative("export_wh", export_wh)
    validation.require_non_negative("import_wh", import_wh)
    return export_wh - import_wh


def meter_drift_bp_per_year(initial_error_bp: int, current_error_bp: int, years: int) -> int:
    """Signed yearly drift between two accuracy tests.

    A meter drifting toward over-registration is a revenue risk in
    nobody's favour; the sign carries the story.
    """
    _require_error_bp("initial_error_bp", initial_error_bp)
    _require_error_bp("current_error_bp", current_error_bp)
    validation.require_positive("years", years)
    return (current_error_bp - initial_error_bp) // years


def pulse_constant_energy_wh(pulses: int, pulses_per_kwh: int) -> int:
    """Energy behind a counted pulse train from the meter LED.

    Site checks count flashes against a known load, so the constant
    converts the count back into watt-hours for comparison.
    """
    validation.require_non_negative("pulses", pulses)
    validation.require_positive("pulses_per_kwh", pulses_per_kwh)
    return pulses * 1_000 // pulses_per_kwh


def check_meter_deviation_bp(main_wh: int, check_wh: int) -> int | None:
    """Symmetric deviation between main and check meters, signed.

    Neither meter is truth, so the gap is judged against their
    average; two silent meters leave the deviation unknown.
    """
    validation.require_non_negative("main_wh", main_wh)
    validation.require_non_negative("check_wh", check_wh)
    if main_wh == 0 and check_wh == 0:
        return None
    return (main_wh - check_wh) * 2 * validation.FULL_BP // (main_wh + check_wh)


def billing_determinant_wh(measured_wh: int, multiplier: int, adjustment_wh: int) -> int:
    """Billable energy: scaled reading plus a signed adjustment.

    Adjustments correct past estimates either way, but a determinant
    below zero would bill negative energy and is refused.
    """
    validation.require_non_negative("measured_wh", measured_wh)
    validation.require_range("multiplier", multiplier, 1, _MAX_MULTIPLIER)
    determinant_wh = measured_wh * multiplier + adjustment_wh
    if determinant_wh < 0:
        raise errors.InputError(
            "bad_value", "adjustment_wh takes the billing determinant below zero"
        )
    return determinant_wh


def loss_adjustment_factor_bp(line_loss_bp: int, transformer_loss_bp: int) -> int:
    """Gross-up factor recovering line and transformer losses.

    Losses compound on what survives each stage, so the factor is
    the reciprocal of the surviving share, always above 10_000 bp
    when any loss is present.
    """
    validation.require_bp("line_loss_bp", line_loss_bp, maximum=validation.FULL_BP - 1)
    validation.require_bp(
        "transformer_loss_bp", transformer_loss_bp, maximum=validation.FULL_BP - 1
    )
    surviving_bp = (
        (validation.FULL_BP - line_loss_bp)
        * (validation.FULL_BP - transformer_loss_bp)
        // validation.FULL_BP
    )
    return validation.FULL_BP * validation.FULL_BP // surviving_bp
