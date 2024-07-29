"""Seeded properties over round-five market arithmetic."""

import random

from solarline import capacity_market_math as capacity
from solarline import demand_charge_math as demand
from solarline import energy_arbitrage_math as arbitrage
from solarline import peer_to_peer_trading_math as peer


def test_discharge_never_exceeds_charge() -> None:
    rng = random.Random(20261226)
    for _ in range(200):
        charged = rng.randint(0, 5_000_000)
        efficiency = rng.randint(0, 10_000)
        discharged = arbitrage.discharged_wh(charged, efficiency)
        assert 0 <= discharged <= charged
        loss = arbitrage.arbitrage_round_trip_loss_wh(charged, efficiency)
        assert discharged + loss == charged


def test_charge_for_target_covers_discharge() -> None:
    rng = random.Random(109)
    for _ in range(200):
        target = rng.randint(1, 1_000_000)
        efficiency = rng.randint(1000, 10_000)
        charged = arbitrage.charge_energy_for_target_discharge_wh(target, efficiency)
        assert arbitrage.discharged_wh(charged, efficiency) >= target - 1


def test_break_even_price_covers_charge_cost() -> None:
    rng = random.Random(113)
    for _ in range(100):
        price = rng.randint(1, 200)
        efficiency = rng.randint(1000, 10_000)
        break_even = arbitrage.break_even_discharge_price_cents_per_kwh(price, efficiency)
        assert break_even * efficiency >= price * 10_000 - efficiency


def test_derated_capacity_bounded_by_nameplate() -> None:
    rng = random.Random(127)
    for _ in range(100):
        nameplate = rng.randint(0, 10_000_000)
        derating = rng.randint(0, 10_000)
        assert capacity.market_derated_capacity_w(nameplate, derating) <= nameplate


def test_capacity_needed_covers_obligation() -> None:
    rng = random.Random(131)
    for _ in range(100):
        obligation = rng.randint(1, 5_000_000)
        derating = rng.randint(1000, 10_000)
        needed = capacity.capacity_needed_for_obligation_w(obligation, derating)
        assert capacity.market_derated_capacity_w(needed, derating) >= obligation - 1


def test_matched_volume_is_minimum() -> None:
    rng = random.Random(137)
    for _ in range(200):
        offer = rng.randint(0, 1_000_000)
        wanted = rng.randint(0, 1_000_000)
        matched = peer.matched_volume_wh(offer, wanted)
        assert matched == min(offer, wanted)
        assert peer.unmatched_offer_wh(offer, matched) == offer - matched
        assert peer.unmatched_demand_wh(wanted, matched) == wanted - matched


def test_fee_split_adds_to_platform_fee() -> None:
    rng = random.Random(139)
    for _ in range(200):
        value = rng.randint(0, 10_000_000)
        fee_bp = rng.randint(0, 3000)
        seller_share = rng.randint(0, 10_000)
        total = peer.platform_fee_cents(value, fee_bp)
        split = peer.seller_fee_cents(value, fee_bp, seller_share) + peer.buyer_fee_cents(
            value, fee_bp, seller_share
        )
        assert abs(split - total) <= 1


def test_demand_shaving_saving_non_negative() -> None:
    rng = random.Random(149)
    for _ in range(100):
        peak = rng.randint(0, 5_000_000)
        shaved = rng.randint(0, peak)
        rate = rng.randint(0, 5000)
        assert demand.shaving_savings_cents(peak, peak - shaved, rate) >= 0
