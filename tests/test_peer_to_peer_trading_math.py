"""Exact-value and refusal tests for peer-to-peer trading arithmetic."""

from solarline.peer_to_peer_trading_math import (
    average_trade_price_cents_per_kwh,
    buyer_fee_cents,
    buyer_saving_vs_grid_cents,
    buyer_total_cents,
    match_rate_bp,
    matched_volume_wh,
    participant_settlement_balance_cents,
    platform_fee_cents,
    seller_fee_cents,
    seller_premium_vs_export_cents,
    seller_proceeds_cents,
    trade_value_cents,
    unmatched_demand_wh,
    unmatched_offer_wh,
)
from tests.conftest import refuses


def test_matched_volume_is_the_smaller_side() -> None:
    assert matched_volume_wh(8_000, 6_000) == 6_000
    assert matched_volume_wh(5_000, 9_000) == 5_000
    assert matched_volume_wh(0, 9_000) == 0


def test_unmatched_remainders_on_both_sides() -> None:
    assert unmatched_offer_wh(8_000, 6_000) == 2_000
    assert unmatched_demand_wh(9_000, 6_000) == 3_000
    assert unmatched_offer_wh(6_000, 6_000) == 0


def test_match_rate_and_unknown() -> None:
    assert match_rate_bp(6_000, 8_000) == 7_500
    assert match_rate_bp(8_000, 8_000) == 10_000
    assert match_rate_bp(0, 0) is None


def test_trade_value_and_platform_fee_truncate() -> None:
    assert trade_value_cents(6_000, 18) == 108
    assert trade_value_cents(999, 18) == 17
    assert platform_fee_cents(108, 500) == 5
    assert platform_fee_cents(10_000, 250) == 250


def test_fee_split_reconciles_to_the_whole_fee() -> None:
    assert seller_fee_cents(10_000, 250, 6_000) == 150
    assert buyer_fee_cents(10_000, 250, 6_000) == 100
    assert seller_fee_cents(9_999, 333, 3_333) == 110
    assert buyer_fee_cents(9_999, 333, 3_333) == 222
    assert platform_fee_cents(9_999, 333) == 332


def test_seller_proceeds_and_buyer_total() -> None:
    assert seller_proceeds_cents(10_000, 250, 6_000) == 9_850
    assert buyer_total_cents(10_000, 250, 6_000) == 10_100
    assert seller_proceeds_cents(10_000, 0, 6_000) == 10_000
    assert buyer_total_cents(10_000, 250, 10_000) == 10_000


def test_buyer_saving_vs_grid_is_signed() -> None:
    assert buyer_saving_vs_grid_cents(6_000, 30, 18) == 72
    assert buyer_saving_vs_grid_cents(6_000, 15, 18) == -18
    assert buyer_saving_vs_grid_cents(999, 30, 18) == 11
    assert buyer_saving_vs_grid_cents(999, 18, 30) == -11


def test_seller_premium_vs_export_is_signed() -> None:
    assert seller_premium_vs_export_cents(6_000, 18, 5) == 78
    assert seller_premium_vs_export_cents(6_000, 4, 5) == -6
    assert seller_premium_vs_export_cents(6_000, 5, 5) == 0


def test_settlement_balance_and_average_price() -> None:
    assert participant_settlement_balance_cents(9_850, 2_000) == 7_850
    assert participant_settlement_balance_cents(100, 250) == -150
    assert average_trade_price_cents_per_kwh(108, 6_000) == 18
    assert average_trade_price_cents_per_kwh(100, 0) is None


def test_matched_beyond_either_side_is_refused() -> None:
    refuses(lambda: unmatched_offer_wh(8_000, 8_001))
    refuses(lambda: unmatched_demand_wh(9_000, 9_001))
    refuses(lambda: match_rate_bp(8_001, 8_000))


def test_fee_and_split_outside_bp_are_refused() -> None:
    refuses(lambda: platform_fee_cents(10_000, 10_001))
    refuses(lambda: seller_fee_cents(10_000, 250, -1))
    refuses(lambda: buyer_fee_cents(10_000, 10_001, 6_000))
    refuses(lambda: seller_proceeds_cents(10_000, 250, 10_001))
    refuses(lambda: buyer_total_cents(10_000, -1, 6_000))


def test_negative_volume_prices_and_money_are_refused() -> None:
    refuses(lambda: matched_volume_wh(-1, 6_000))
    refuses(lambda: trade_value_cents(6_000, -1))
    refuses(lambda: buyer_saving_vs_grid_cents(6_000, -1, 18))
    refuses(lambda: seller_premium_vs_export_cents(-1, 18, 5))
    refuses(lambda: participant_settlement_balance_cents(-1, 250))
    refuses(lambda: average_trade_price_cents_per_kwh(-1, 6_000))
