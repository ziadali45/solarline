"""Virtual power plant aggregation, dispatch and settlement arithmetic.

Money is integer cents, ratios are integer basis points (bp, where ``validation.FULL_BP`` is 100%),
capacity is watts (W), energy is watt-hours (Wh) and durations are whole minutes or seconds
where named. All arithmetic is exact integer arithmetic; where a division cannot be exact the
rounding direction is stated in the function docstring. A ratio or rate whose denominator is
absent returns ``None`` -- unknown -- rather than a fabricated zero, while a positive numerator
against an absent denominator is refused where the domain makes it a contradiction. Shortfalls,
balances and settlements stay signed: owing money and missing a commitment are real states, not
errors to clamp away.
"""

from __future__ import annotations

from solarline import validation

__all__ = [
    "aggregated_capacity_w",
    "availability_payment_cents",
    "baseline_adjustment_wh",
    "capacity_shortfall_w",
    "dispatchable_energy_wh",
    "energy_payment_cents",
    "event_delivery_bp",
    "fleet_availability_bp",
    "load_reduction_wh",
    "minimum_bid_shortfall_w",
    "net_settlement_cents",
    "non_delivery_penalty_cents",
    "ramp_capability_w_per_minute",
    "rebound_wh",
    "response_time_headroom_seconds",
    "settlement_share_cents",
]


def aggregated_capacity_w(asset_count: int, capacity_per_asset_w: int, availability_bp: int) -> int:
    """Fleet capacity expected available from identical assets.

    Nameplate capacity is derated by the share of assets expected online, flooring so the fleet
    never bids watts it does not expect to have.
    """
    validation.require_non_negative("asset_count", asset_count)
    validation.require_non_negative("capacity_per_asset_w", capacity_per_asset_w)
    validation.require_bp("availability_bp", availability_bp)
    return asset_count * capacity_per_asset_w * availability_bp // validation.FULL_BP


def dispatchable_energy_wh(capacity_w: int, duration_minutes: int, availability_bp: int) -> int:
    """Energy a dispatch of stated capacity can deliver over a window.

    Capacity, window length and availability combine before one flooring division, so short
    windows do not lose their energy to an early truncation of the available watts.
    """
    validation.require_non_negative("capacity_w", capacity_w)
    validation.require_non_negative("duration_minutes", duration_minutes)
    validation.require_bp("availability_bp", availability_bp)
    return capacity_w * duration_minutes * availability_bp // (60 * validation.FULL_BP)


def capacity_shortfall_w(committed_w: int, available_w: int) -> int:
    """Committed capacity the fleet cannot currently cover, in watts.

    Signed: positive is a shortfall to buy back or shed, negative is spare capacity above the
    commitment, and settlement needs to tell the two apart.
    """
    validation.require_non_negative("committed_w", committed_w)
    validation.require_non_negative("available_w", available_w)
    return committed_w - available_w


def event_delivery_bp(delivered_wh: int, dispatched_wh: int) -> int | None:
    """Share of a dispatch instruction actually delivered, in bp.

    Delivering more than was dispatched is a metering contradiction and is refused; no dispatch
    leaves delivery unknown.
    """
    return validation.ratio_bp("delivered_wh", delivered_wh, "dispatched_wh", dispatched_wh)


def availability_payment_cents(
    committed_w: int,
    rate_cents_per_kw: int,
    performance_bp: int,
) -> int:
    """Capacity payment for committed watts, scaled by performance.

    Priced per committed kilowatt and reduced by the performance factor the market applied,
    flooring to whole cents once.
    """
    validation.require_non_negative("committed_w", committed_w)
    validation.require_non_negative("rate_cents_per_kw", rate_cents_per_kw)
    validation.require_bp("performance_bp", performance_bp)
    return committed_w * rate_cents_per_kw * performance_bp // (1_000 * validation.FULL_BP)


def energy_payment_cents(delivered_wh: int, price_cents_per_kwh: int) -> int:
    """Energy payment for delivered watt-hours at a per-kWh price.

    The conversion floors, so a part cent of energy value is never settled as if it were whole.
    """
    validation.require_non_negative("delivered_wh", delivered_wh)
    validation.require_non_negative("price_cents_per_kwh", price_cents_per_kwh)
    return delivered_wh * price_cents_per_kwh // 1_000


def non_delivery_penalty_cents(shortfall_wh: int, penalty_cents_per_kwh: int) -> int:
    """Penalty owed for energy committed but not delivered.

    Charged per kilowatt-hour of shortfall, flooring like the energy payment it offsets so the
    two sides of settlement use the same rounding.
    """
    validation.require_non_negative("shortfall_wh", shortfall_wh)
    validation.require_non_negative("penalty_cents_per_kwh", penalty_cents_per_kwh)
    return shortfall_wh * penalty_cents_per_kwh // 1_000


def net_settlement_cents(capacity_cents: int, energy_cents: int, penalty_cents: int) -> int:
    """Settlement after penalties are set against capacity and energy.

    Signed: a negative settlement is money the fleet owes back, which a floored zero would
    quietly forgive.
    """
    validation.require_non_negative("capacity_cents", capacity_cents)
    validation.require_non_negative("energy_cents", energy_cents)
    validation.require_non_negative("penalty_cents", penalty_cents)
    return capacity_cents + energy_cents - penalty_cents


def baseline_adjustment_wh(baseline_wh: int, adjustment_bp: int) -> int:
    """Baseline energy after a signed percentage adjustment.

    Weather and same-day adjustments move a baseline both ways, so the adjustment is signed
    within one whole baseline either way; the adjusted baseline floors to whole watt-hours.
    """
    validation.require_non_negative("baseline_wh", baseline_wh)
    validation.require_range(
        "adjustment_bp", adjustment_bp, -validation.FULL_BP, validation.FULL_BP
    )
    return baseline_wh * (validation.FULL_BP + adjustment_bp) // validation.FULL_BP


def load_reduction_wh(baseline_wh: int, actual_wh: int) -> int:
    """Demand reduction against baseline during an event, in Wh.

    Signed: negative means load rose above baseline during the event, the opposite of what was
    dispatched, and must not be reported as a zero reduction.
    """
    validation.require_non_negative("baseline_wh", baseline_wh)
    validation.require_non_negative("actual_wh", actual_wh)
    return baseline_wh - actual_wh


def rebound_wh(reduced_wh: int, rebound_bp: int) -> int:
    """Load expected to return after an event ends, in watt-hours.

    Deferred demand comes back as a share of what was reduced, flooring so the rebound forecast
    never overstates the snap-back.
    """
    validation.require_non_negative("reduced_wh", reduced_wh)
    validation.require_bp("rebound_bp", rebound_bp)
    return reduced_wh * rebound_bp // validation.FULL_BP


def fleet_availability_bp(online_assets: int, total_assets: int) -> int | None:
    """Share of enrolled assets currently online, in bp.

    More assets online than enrolled is refused; an empty fleet has unknown availability rather
    than a perfect score.
    """
    return validation.ratio_bp("online_assets", online_assets, "total_assets", total_assets)


def response_time_headroom_seconds(required_seconds: int, actual_seconds: int) -> int:
    """Margin between the required response time and the actual one.

    Signed: negative headroom is exactly how late the fleet responded, which compliance
    reporting needs unclamped.
    """
    validation.require_non_negative("required_seconds", required_seconds)
    validation.require_non_negative("actual_seconds", actual_seconds)
    return required_seconds - actual_seconds


def ramp_capability_w_per_minute(capacity_w: int, ramp_minutes: int) -> int | None:
    """Watts per minute the fleet must move to reach full capacity.

    Rounds up, because promising a slower ramp than the window allows would miss the dispatch.
    No capacity needs no ramp; capacity with no time to ramp has no finite rate, so unknown.
    """
    validation.require_non_negative("capacity_w", capacity_w)
    validation.require_non_negative("ramp_minutes", ramp_minutes)
    if capacity_w == 0:
        return 0
    if ramp_minutes == 0:
        return None
    return validation.ceil_div(capacity_w, ramp_minutes)


def minimum_bid_shortfall_w(minimum_bid_w: int, aggregated_w: int) -> int:
    """Watts still needed to reach a market's minimum bid size.

    Signed: negative means the fleet already clears the minimum with watts to spare, which
    decides whether recruiting more assets is urgent or optional.
    """
    validation.require_non_negative("minimum_bid_w", minimum_bid_w)
    validation.require_non_negative("aggregated_w", aggregated_w)
    return minimum_bid_w - aggregated_w


def settlement_share_cents(total_settlement_cents: int, participant_share_bp: int) -> int:
    """One participant's share of a signed fleet settlement.

    The total may be money owed back, so it is signed within a wide sanity band. The share
    truncates toward zero: a participant never owes a fraction of a cent more than their exact
    share of a negative settlement.
    """
    validation.require_range(
        "total_settlement_cents",
        total_settlement_cents,
        -1_000_000_000_000,
        1_000_000_000_000,
    )
    validation.require_bp("participant_share_bp", participant_share_bp)
    share_cents = abs(total_settlement_cents) * participant_share_bp // validation.FULL_BP
    if total_settlement_cents < 0:
        return -share_cents
    return share_cents
