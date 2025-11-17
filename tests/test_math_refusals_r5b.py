"""Structural and market arithmetic refuses contradictions."""

import pytest

from solarline import capacity_market_math as capacity
from solarline import energy_arbitrage_math as arbitrage
from solarline import peer_to_peer_trading_math as peer
from solarline import wind_uplift_math as wind
from tests.conftest import assert_input_error


@pytest.mark.parametrize(
    "call",
    [
        lambda: wind.velocity_pressure_newtons_per_m2(-1),
        lambda: wind.fastener_count_required(1000, 0),
        lambda: wind.edge_zone_share_bp(2000, 1000),
        lambda: arbitrage.discharged_wh(1000, 10_001),
        lambda: arbitrage.charge_energy_for_target_discharge_wh(1000, 0),
        lambda: capacity.market_derated_capacity_w(1000, 10_001),
        lambda: capacity.capacity_needed_for_obligation_w(1000, 0),
        lambda: capacity.obligation_coverage_bp(-1, 1000),
        lambda: peer.matched_volume_wh(-1, 1000),
        lambda: peer.unmatched_offer_wh(1000, 2000),
        lambda: peer.platform_fee_cents(1000, 10_001),
        lambda: peer.seller_fee_cents(1000, 500, 10_001),
    ],
)
def test_structural_and_market_refusals(call: object) -> None:
    with assert_input_error():
        call()  # type: ignore[operator]


def test_unknown_ratios_stay_none() -> None:
    assert wind.fastener_load_newtons(1000, 0) is None
    assert capacity.obligation_coverage_bp(1000, 0) is None
    assert peer.match_rate_bp(0, 0) is None
    assert arbitrage.spread_capture_bp(0, 0) is None
