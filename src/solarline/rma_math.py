"""Returns-merchandise (RMA) arithmetic for solar PV equipment.

Money is integer cents, ratios are integer basis points
(10000 bp = 100%), energy is watt-hours (Wh) where named and
durations are whole days.  Models are stated per function; a
rate with no denominator is unknown, never a fabricated zero.
"""

from solarline import validation
from solarline.errors import InputError

__all__ = [
    "approval_rate_bp",
    "backlog_clearance_days",
    "claim_ageing_bucket",
    "closure_rate_bp",
    "freight_per_unit_cents",
    "manufacturer_recovery_rate_bp",
    "repeat_return_rate_bp",
    "replacement_lead_time_days",
    "restock_fee_cents",
    "rma_unit_economics_cents",
    "shipping_cost_split_cents",
    "turnaround_days",
]


def turnaround_days(received_day: int, closed_day: int) -> int:
    """Whole days from an RMA being received to it being closed.

    Same-day closure is zero days.  A closure dated before receipt
    is a recording error and is refused rather than reported as a
    negative turnaround that would flatter the average.
    """
    validation.require_non_negative("received_day", received_day)
    validation.require_non_negative("closed_day", closed_day)
    if closed_day < received_day:
        raise InputError("bad_value", "closed_day must not precede received_day")
    return closed_day - received_day


def approval_rate_bp(approved: int, submitted: int) -> int | None:
    """Share of submitted RMAs that were approved, in bp.

    Approvals are counted against submissions in the same period;
    with nothing submitted the rate is unknown, not perfect.
    """
    return validation.ratio_bp("approved", approved, "submitted", submitted)


def shipping_cost_split_cents(total_cents: int, customer_share_bp: int) -> tuple[int, int]:
    """Split return shipping into (customer, manufacturer) shares.

    The customer share rounds up so the manufacturer's contribution
    is never overstated by a fraction of a cent, and the two parts
    always sum to the freight bill being split.
    """
    validation.require_non_negative("total_cents", total_cents)
    validation.require_bp("customer_share_bp", customer_share_bp)
    customer_cents = validation.ceil_div(total_cents * customer_share_bp, 10_000)
    return customer_cents, total_cents - customer_cents


def restock_fee_cents(item_value_cents: int, fee_bp: int, condition_bp: int) -> int:
    """Restocking fee scaled by how far the unit falls short of pristine.

    A unit returned in perfect condition (10000 bp) attracts no fee;
    the fee grows with the shortfall from pristine, because that
    shortfall is the refurbishment the fee exists to cover.
    """
    validation.require_non_negative("item_value_cents", item_value_cents)
    validation.require_bp("fee_bp", fee_bp)
    validation.require_bp("condition_bp", condition_bp)
    shortfall_bp = 10_000 - condition_bp
    return item_value_cents * fee_bp * shortfall_bp // 100_000_000


def replacement_lead_time_days(processing_days: int, transit_days: int, buffer_bp: int) -> int:
    """Promised days until a replacement unit arrives on site.

    Processing and transit are added, then a contingency buffer as
    a share of that subtotal, rounded up because a promise made in
    whole days must cover the fractional day the buffer implies.
    """
    validation.require_non_negative("processing_days", processing_days)
    validation.require_non_negative("transit_days", transit_days)
    validation.require_bp("buffer_bp", buffer_bp)
    subtotal = processing_days + transit_days
    return subtotal + validation.ceil_div(subtotal * buffer_bp, 10_000)


def claim_ageing_bucket(days_open: int) -> str:
    """Ageing band for an open RMA, for triage queues.

    Stated bands: up to a week is current, to a month is watch,
    to a quarter is stale, and anything older is critical.  The
    band boundaries are inclusive of their upper day.
    """
    validation.require_non_negative("days_open", days_open)
    if days_open <= 7:
        return "current"
    if days_open <= 30:
        return "watch"
    if days_open <= 90:
        return "stale"
    return "critical"


def manufacturer_recovery_rate_bp(recovered_cents: int, claimed_cents: int) -> int | None:
    """Share of claimed value actually recovered from the manufacturer.

    Recovery is measured in money, not unit count, so expensive
    failures weigh more.  Nothing claimed leaves the rate unknown.
    """
    return validation.ratio_bp("recovered_cents", recovered_cents, "claimed_cents", claimed_cents)


def backlog_clearance_days(backlog_units: int, daily_capacity: int) -> int | None:
    """Days to clear the RMA backlog at the current processing rate.

    A part-used final day still counts as a day of waiting, so the
    division rounds up.  With no daily capacity a non-empty backlog
    never clears and the answer is unknown rather than infinite;
    an empty backlog needs no days regardless of capacity.
    """
    validation.require_non_negative("backlog_units", backlog_units)
    validation.require_non_negative("daily_capacity", daily_capacity)
    if backlog_units == 0:
        return 0
    if daily_capacity == 0:
        return None
    return validation.ceil_div(backlog_units, daily_capacity)


def rma_unit_economics_cents(
    recovered_cents: int,
    shipping_cents: int,
    handling_cents: int,
    replacement_cents: int,
) -> int:
    """Net money outcome of one RMA, signed.

    Recovered value is set against freight, handling labour and the
    replacement unit.  A negative result means the return cost more
    than it recovered, which is exactly the signal for tightening
    approval policy, so it is never floored at zero.
    """
    validation.require_non_negative("recovered_cents", recovered_cents)
    validation.require_non_negative("shipping_cents", shipping_cents)
    validation.require_non_negative("handling_cents", handling_cents)
    validation.require_non_negative("replacement_cents", replacement_cents)
    return recovered_cents - shipping_cents - handling_cents - replacement_cents


def repeat_return_rate_bp(repeat_units: int, total_units: int) -> int | None:
    """Share of returned units that had already been returned before.

    A rising repeat rate points at repairs that do not hold or at a
    faulty batch cycling through the fleet.  No returns at all
    leaves the rate unknown.
    """
    return validation.ratio_bp("repeat_units", repeat_units, "total_units", total_units)


def closure_rate_bp(closed: int, opened: int) -> int | None:
    """Closures as a share of openings in a period, in bp.

    Closures may exceed openings while an old backlog drains, so
    values above 10000 bp are real and reported as-is.  Closures
    with nothing opened and no backlog implied are still counted
    only against a stated opening figure; zero openings is unknown.
    """
    validation.require_non_negative("closed", closed)
    validation.require_non_negative("opened", opened)
    if opened == 0:
        return None
    return closed * 10_000 // opened


def freight_per_unit_cents(total_freight_cents: int, units: int) -> int | None:
    """Freight cost attributed to each unit in a return shipment.

    Attribution rounds up so the per-unit figures recover the whole
    freight bill.  Freight with no units to carry it is refused;
    neither freight nor units is unknown.
    """
    validation.require_non_negative("total_freight_cents", total_freight_cents)
    validation.require_non_negative("units", units)
    if units == 0:
        if total_freight_cents > 0:
            raise InputError("bad_value", "total_freight_cents given without units")
        return None
    return validation.ceil_div(total_freight_cents, units)
