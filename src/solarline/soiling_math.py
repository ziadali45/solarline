"""Soiling arithmetic for photovoltaic arrays, in exact integers.

Losses and recovery are basis points, where 10000 bp is the whole
output, money is integer cents, rainfall is whole millimetres and
time is whole days.  No float enters a result, so a cleaning
schedule derived here can be checked by hand from the stated rates.

Dust does not accumulate without limit.  Early deposition sticks to
clean glass and costs yield quickly; later dust lands on dust, some
of it sheds, and the loss bends toward a saturation ceiling set by
the site.  The accumulation model is therefore the rational curve
``saturation * load / (saturation + load)`` where ``load`` is days
times the daily rate: it starts at the stated daily rate, reaches
half the saturation loss when the load equals the ceiling, and
approaches but never exceeds that ceiling.  A caller with a measured
linear rate over a short dry spell states a high saturation and the
curve is nearly straight over the window that matters.

Cleaning is an economic decision, not a calendar habit.  Each cycle
pays one cleaning fee and loses yield that grows through the cycle;
cleaning often wastes fees on nearly clean glass, cleaning rarely
lets the average loss climb.  The cycle-cost model books the lost
yield at the average loss over the interval (half the end-of-cycle
linear loss, the mean of a ramp from clean), and the optimum search
compares cost per day across every admissible interval by exact
cross-multiplication, so no rounding decides between two intervals
and the shorter interval wins an exact tie, since it also carries
less risk if the dust rate was understated.

Rain is a partial clean, not a reset.  Wash recovery follows the
same saturating shape: each millimetre removes a stated share of
what the previous millimetres left, so the first millimetre does the
most work and no amount of rain in this model quite reaches a
hand-cleaned panel; recovery and residue come from one equation.

Nothing is clamped.  Negative rates, a saturation above the whole
output, a cleaning search over an empty interval range and
non-integer readings such as ``None`` raise ``InputError`` with a
stable code instead of producing a schedule from unusable figures.
"""

from __future__ import annotations

from solarline import validation
from solarline.errors import InputError

__all__ = [
    "average_soiling_loss_bp",
    "cleaning_cycle_cost_cents",
    "optimal_cleaning_interval_days",
    "rain_recovery_bp",
    "soiling_after_rain_bp",
    "soiling_loss_bp",
]


def _require_int(field: str, value: int) -> int:
    """Refuse ``None``, booleans and other non-integer readings.

    The shared validators compare values directly, so a missing or
    mistyped reading must become a typed refusal here rather than
    leaking a ``TypeError`` to the caller.
    """
    if type(value) is not int:
        raise InputError("bad_value", f"{field} must be a whole number")
    return value


def _require_rate(field: str, value: int) -> int:
    """Refuse a daily soiling rate outside a plausible stated band.

    A rate above 1000 bp per day would soil a panel past a tenth of
    its output overnight; that marks a unit error in the survey
    figure (percent typed where basis points were asked) and is
    refused rather than scheduled around.
    """
    _require_int(field, value)
    return validation.require_bp(field, value, maximum=1000)


def soiling_loss_bp(
    days_since_cleaning: int,
    rate_bp_per_day: int,
    saturation_bp: int,
) -> int:
    """Yield loss after a dry spell, bending toward a ceiling.

    ``rate_bp_per_day`` is the loss added per day on clean glass and
    ``saturation_bp`` the worst loss the site reaches however long
    the dry spell runs.  The loss is ``saturation * load /
    (saturation + load)`` with ``load`` the days times the rate, so
    it equals half the ceiling when the accumulated load reaches the
    ceiling, and a freshly cleaned array loses nothing.
    """
    _require_int("days_since_cleaning", days_since_cleaning)
    _require_int("saturation_bp", saturation_bp)
    validation.require_non_negative("days_since_cleaning", days_since_cleaning)
    _require_rate("rate_bp_per_day", rate_bp_per_day)
    validation.require_bp("saturation_bp", saturation_bp)
    load_bp = days_since_cleaning * rate_bp_per_day
    if load_bp == 0 or saturation_bp == 0:
        return 0
    return saturation_bp * load_bp // (saturation_bp + load_bp)


def average_soiling_loss_bp(interval_days: int, rate_bp_per_day: int) -> int:
    """Mean loss over a cleaning interval, for cycle costing.

    Loss ramps from nothing on cleaning day to ``interval * rate``
    by the next clean, so its mean over the cycle is half the
    end-of-cycle figure.  This is the linear short-spell model used
    for costing, where intervals are short enough that saturation
    has not yet bent the curve; an interval whose end loss would
    exceed the whole output is refused as outside that model.
    """
    _require_int("interval_days", interval_days)
    validation.require_positive("interval_days", interval_days)
    _require_rate("rate_bp_per_day", rate_bp_per_day)
    end_loss_bp = interval_days * rate_bp_per_day
    if end_loss_bp > 10000:
        raise InputError(
            "bad_value",
            "interval loss exceeds the whole output; shorten the interval or lower the rate",
        )
    return end_loss_bp // 2


def cleaning_cycle_cost_cents(
    interval_days: int,
    daily_yield_value_cents: int,
    rate_bp_per_day: int,
    cleaning_cost_cents: int,
) -> int:
    """Full cost of one cleaning cycle: the fee plus the lost yield.

    ``daily_yield_value_cents`` is what a clean array earns per day,
    so the yield lost over the cycle is that value times the average
    loss share times the interval length.  The lost-yield term is
    floored to whole cents; the cleaning fee is added verbatim, so a
    free clean (rain crew, warranty visit) is stated as zero rather
    than omitted.
    """
    _require_int("daily_yield_value_cents", daily_yield_value_cents)
    _require_int("cleaning_cost_cents", cleaning_cost_cents)
    validation.require_non_negative("daily_yield_value_cents", daily_yield_value_cents)
    validation.require_non_negative("cleaning_cost_cents", cleaning_cost_cents)
    average_bp = average_soiling_loss_bp(interval_days, rate_bp_per_day)
    lost_cents = daily_yield_value_cents * average_bp * interval_days // 10000
    return cleaning_cost_cents + lost_cents


def optimal_cleaning_interval_days(
    daily_yield_value_cents: int,
    rate_bp_per_day: int,
    cleaning_cost_cents: int,
    max_interval_days: int,
) -> int:
    """Interval minimising cost per day, searched exactly.

    Every interval from one day to ``max_interval_days`` is costed
    with :func:`cleaning_cycle_cost_cents` and compared on cost per
    day by cross-multiplication, so the comparison itself introduces
    no rounding.  The shorter interval wins an exact tie.  Cheap
    cleaning or valuable yield pulls the optimum short; an expensive
    crew or slow soiling pushes it long.  Intervals whose end loss
    would exceed the whole output end the search, since the linear
    costing model does not cover them.
    """
    _require_int("max_interval_days", max_interval_days)
    validation.require_range("max_interval_days", max_interval_days, 1, 3650)
    # Validate money and rate first, so bad figures are refused.
    cleaning_cycle_cost_cents(1, daily_yield_value_cents, rate_bp_per_day, cleaning_cost_cents)
    best_days = 1
    best_cost = cleaning_cycle_cost_cents(
        1, daily_yield_value_cents, rate_bp_per_day, cleaning_cost_cents
    )
    for days in range(2, max_interval_days + 1):
        if days * rate_bp_per_day > 10000:
            break
        cost = cleaning_cycle_cost_cents(
            days,
            daily_yield_value_cents,
            rate_bp_per_day,
            cleaning_cost_cents,
        )
        # cost/days < best_cost/best_days, compared without division.
        if cost * best_days < best_cost * days:
            best_days = days
            best_cost = cost
    return best_days


def soiling_after_rain_bp(loss_before_bp: int, rainfall_mm: int, wash_bp_per_mm: int) -> int:
    """Soiling loss remaining after rain has washed the array.

    ``wash_bp_per_mm`` states how strongly each millimetre of rain
    works: the residue is ``loss * 10000 / (10000 + rainfall *
    wash)``, so rain totalling a wash strength of 10000 halves the
    loss, and further rain keeps halving what is left rather than
    reaching a hand-cleaned zero.  No rain leaves the loss intact.
    """
    _require_int("loss_before_bp", loss_before_bp)
    _require_int("rainfall_mm", rainfall_mm)
    _require_int("wash_bp_per_mm", wash_bp_per_mm)
    validation.require_bp("loss_before_bp", loss_before_bp)
    validation.require_non_negative("rainfall_mm", rainfall_mm)
    validation.require_bp("wash_bp_per_mm", wash_bp_per_mm)
    wash_bp = rainfall_mm * wash_bp_per_mm
    return loss_before_bp * 10000 // (10000 + wash_bp)


def rain_recovery_bp(loss_before_bp: int, rainfall_mm: int, wash_bp_per_mm: int) -> int:
    """Yield share rain wins back, in basis points of clean output.

    Defined as the loss before the rain minus the residue from
    :func:`soiling_after_rain_bp`, so recovery and residue always
    sum to the original loss and a yield model can book either side
    without the two drifting apart through separate rounding.
    """
    residue_bp = soiling_after_rain_bp(loss_before_bp, rainfall_mm, wash_bp_per_mm)
    return loss_before_bp - residue_bp
