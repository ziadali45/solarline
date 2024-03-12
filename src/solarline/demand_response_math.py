"""Demand response arithmetic in exact integers.

Money is integer cents, rates are integer basis points where
10000 bp is 100 percent, power is watts and energy is watt-hours.
Incentives price curtailed energy in cents per kilowatt-hour.
A baseline or share whose denominator is absent returns None,
signed curtailment and rebound keep their sign, and
out-of-range inputs are refused, never clamped or zeroed.
"""

from __future__ import annotations

from solarline import validation

__all__ = [
    "adjusted_baseline_wh",
    "average_reduction_w",
    "baseline_wh",
    "capacity_payment_cents",
    "committed_delivery_bp",
    "creditable_curtailment_wh",
    "curtailment_bp",
    "curtailment_wh",
    "event_energy_wh",
    "incentive_cents",
    "load_shift_value_cents",
    "net_saving_wh",
    "penalty_cents",
    "rebound_wh",
    "shortfall_wh",
]


def baseline_wh(metered_wh_total: int, sample_count: int) -> int | None:
    """Average baseline energy from comparable non-event periods.

    The average floors, so the baseline a customer is paid
    against is never rounded up in their favour. No samples
    means no baseline exists yet and the answer is unknown.
    """
    validation.require_non_negative("metered_wh_total", metered_wh_total)
    validation.require_non_negative("sample_count", sample_count)
    if sample_count == 0:
        return None
    return metered_wh_total // sample_count


def adjusted_baseline_wh(baseline_wh_value: int, adjustment_bp: int) -> int:
    """Baseline moved by a signed weather or occupancy adjustment.

    The adjustment is signed basis points of the baseline: a
    hotter event day raises it, a quieter one lowers it. An
    adjustment beyond the whole baseline in either direction is
    outside the model and is refused.
    """
    validation.require_non_negative("baseline_wh", baseline_wh_value)
    validation.require_range(
        "adjustment_bp", adjustment_bp, -validation.FULL_BP, validation.FULL_BP
    )
    factor_bp = validation.FULL_BP + adjustment_bp
    return baseline_wh_value * factor_bp // validation.FULL_BP


def curtailment_wh(baseline_wh_value: int, actual_wh: int) -> int:
    """Energy curtailed against baseline, signed.

    Actual use below baseline is a delivered reduction; actual
    use above it is negative curtailment, a load increase during
    the event, and reporting it as zero would hide non-delivery.
    """
    validation.require_non_negative("baseline_wh", baseline_wh_value)
    validation.require_non_negative("actual_wh", actual_wh)
    return baseline_wh_value - actual_wh


def curtailment_bp(baseline_wh_value: int, actual_wh: int) -> int | None:
    """Curtailment as signed basis points of the baseline.

    The share floors on its own denominator, keeping the sign
    of a load increase. A zero baseline has no share to report
    and returns None rather than a fabricated percentage.
    """
    validation.require_non_negative("baseline_wh", baseline_wh_value)
    validation.require_non_negative("actual_wh", actual_wh)
    if baseline_wh_value == 0:
        return None
    curtailed = baseline_wh_value - actual_wh
    return curtailed * validation.FULL_BP // baseline_wh_value


def incentive_cents(curtailed_wh: int, rate_cents_per_kwh: int) -> int:
    """Incentive paid for curtailed energy at a stated rate.

    Only delivered curtailment earns payment, so a negative
    figure is refused here; shortfalls are priced by the
    penalty model instead of netting silently against earnings.
    """
    validation.require_non_negative("curtailed_wh", curtailed_wh)
    validation.require_non_negative("rate_cents_per_kwh", rate_cents_per_kwh)
    return curtailed_wh * rate_cents_per_kwh // 1000


def shortfall_wh(committed_wh: int, delivered_wh: int) -> int:
    """Committed curtailment not delivered, signed.

    Positive is a shortfall the programme may penalise; negative
    is over-delivery, which stays visible because tripping extra
    load has its own cost to the customer.
    """
    validation.require_non_negative("committed_wh", committed_wh)
    validation.require_non_negative("delivered_wh", delivered_wh)
    return committed_wh - delivered_wh


def committed_delivery_bp(delivered_w: int, committed_w: int) -> int | None:
    """Delivered reduction as basis points of the commitment.

    Over-delivery reports above 10000 bp rather than being
    trimmed to a perfect score. No commitment means delivery
    has no denominator and returns None.
    """
    validation.require_non_negative("delivered_w", delivered_w)
    validation.require_non_negative("committed_w", committed_w)
    if committed_w == 0:
        return None
    return delivered_w * validation.FULL_BP // committed_w


def event_energy_wh(reduction_w: int, minutes: int) -> int:
    """Energy a sustained reduction delivers over an event.

    Power times minutes over sixty, floored to whole
    watt-hours, restates a dispatch instruction as the energy
    settlement will actually credit.
    """
    validation.require_non_negative("reduction_w", reduction_w)
    validation.require_non_negative("minutes", minutes)
    return reduction_w * minutes // 60


def average_reduction_w(curtailed_wh: int, minutes: int) -> int:
    """Average reduction power implied by curtailed energy.

    Settlement often checks energy against the power that was
    committed; this restates one as the other. A zero-length
    event has no average and is refused.
    """
    validation.require_non_negative("curtailed_wh", curtailed_wh)
    validation.require_positive("minutes", minutes)
    return curtailed_wh * 60 // minutes


def creditable_curtailment_wh(baseline_wh_value: int, actual_wh: int, cap_bp: int) -> int:
    """Curtailment creditable under an anti-gaming baseline cap.

    Programmes cap the baseline they will pay against so an
    inflated baseline cannot manufacture curtailment. The cap
    floors first; actual use above the capped baseline leaves
    signed negative credit rather than a quiet zero.
    """
    validation.require_non_negative("baseline_wh", baseline_wh_value)
    validation.require_non_negative("actual_wh", actual_wh)
    validation.require_bp("cap_bp", cap_bp)
    capped_wh = baseline_wh_value * cap_bp // validation.FULL_BP
    return capped_wh - actual_wh


def rebound_wh(post_event_wh: int, baseline_wh_value: int) -> int:
    """Load rebound after an event, signed against baseline.

    Deferred load returning at once shows as positive rebound;
    use still below baseline afterwards is negative, a genuine
    saving that outlasted the event window.
    """
    validation.require_non_negative("post_event_wh", post_event_wh)
    validation.require_non_negative("baseline_wh", baseline_wh_value)
    return post_event_wh - baseline_wh_value


def net_saving_wh(curtailed_wh: int, post_event_wh: int, baseline_wh_value: int) -> int:
    """Event curtailment net of the rebound that followed it.

    A programme that only moves load by an hour saves less than
    the event figure claims. The result is signed: rebound
    larger than curtailment means the event cost energy overall.
    """
    validation.require_non_negative("curtailed_wh", curtailed_wh)
    validation.require_non_negative("post_event_wh", post_event_wh)
    validation.require_non_negative("baseline_wh", baseline_wh_value)
    return curtailed_wh - (post_event_wh - baseline_wh_value)


def capacity_payment_cents(committed_w: int, rate_cents_per_kw_month: int, months: int) -> int:
    """Availability payment for committed reduction capacity.

    Capacity is paid per kilowatt-month whether or not events
    are called, so committed watts price at a thousandth of
    the rate times the months enrolled, floored once.
    """
    validation.require_non_negative("committed_w", committed_w)
    validation.require_non_negative("rate_cents_per_kw_month", rate_cents_per_kw_month)
    validation.require_positive("months", months)
    return committed_w * rate_cents_per_kw_month * months // 1000


def penalty_cents(shortfall_wh_value: int, penalty_rate_cents_per_kwh: int, cap_cents: int) -> int:
    """Penalty for undelivered curtailment, under a contractual cap.

    The uncapped penalty floors to cents first, then the cap
    the customer agreed to applies. The cap is a contract term,
    not a clamp hiding an input error.
    """
    validation.require_non_negative("shortfall_wh", shortfall_wh_value)
    validation.require_non_negative("penalty_rate_cents_per_kwh", penalty_rate_cents_per_kwh)
    validation.require_non_negative("cap_cents", cap_cents)
    uncapped = shortfall_wh_value * penalty_rate_cents_per_kwh // 1000
    return min(uncapped, cap_cents)


def load_shift_value_cents(
    shifted_wh: int,
    peak_price_cents_per_kwh: int,
    offpeak_price_cents_per_kwh: int,
) -> int:
    """Value of moving load from peak to off-peak hours, signed.

    Each shifted kilowatt-hour avoids the peak price and pays
    the off-peak price instead. When the spread inverts, the
    shift lost money and the negative result says so.
    """
    validation.require_non_negative("shifted_wh", shifted_wh)
    validation.require_non_negative("peak_price_cents_per_kwh", peak_price_cents_per_kwh)
    validation.require_non_negative("offpeak_price_cents_per_kwh", offpeak_price_cents_per_kwh)
    spread = peak_price_cents_per_kwh - offpeak_price_cents_per_kwh
    return shifted_wh * spread // 1000
