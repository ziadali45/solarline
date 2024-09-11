"""Exact-value and refusal tests for energy-arbitrage arithmetic."""

from solarline.energy_arbitrage_math import (
    arbitrage_round_trip_loss_wh,
    break_even_discharge_price_cents_per_kwh,
    charge_cost_cents,
    charge_energy_for_target_discharge_wh,
    discharge_revenue_cents,
    discharged_wh,
    equivalent_full_cycles,
    gross_margin_cents,
    margin_per_discharged_kwh_cents,
    net_margin_cents,
    price_spread_cents_per_kwh,
    spread_capture_bp,
    wear_cost_per_cycle_cents,
)
from tests.conftest import refuses


def test_price_spread_is_signed() -> None:
    assert price_spread_cents_per_kwh(8, 25) == 17
    assert price_spread_cents_per_kwh(25, 8) == -17
    assert price_spread_cents_per_kwh(10, 10) == 0


def test_discharged_and_loss_reconcile_to_the_charge() -> None:
    assert discharged_wh(10_000, 8_500) == 8_500
    assert arbitrage_round_trip_loss_wh(10_000, 8_500) == 1_500
    assert discharged_wh(999, 3_333) == 332
    assert arbitrage_round_trip_loss_wh(999, 3_333) == 667
    assert discharged_wh(10_000, 10_000) == 10_000
    assert arbitrage_round_trip_loss_wh(10_000, 0) == 10_000


def test_charge_cost_and_discharge_revenue_truncate() -> None:
    assert charge_cost_cents(10_000, 8) == 80
    assert charge_cost_cents(999, 8) == 7
    assert discharge_revenue_cents(8_500, 25) == 212
    assert discharge_revenue_cents(999, 25) == 24


def test_gross_margin_signed_after_losses() -> None:
    assert gross_margin_cents(10_000, 8, 25, 8_500) == 132
    assert gross_margin_cents(10_000, 20, 15, 8_000) == -80
    assert gross_margin_cents(0, 8, 25, 8_500) == 0


def test_break_even_price_rounds_up_over_the_loss() -> None:
    assert break_even_discharge_price_cents_per_kwh(8, 8_500) == 10
    assert break_even_discharge_price_cents_per_kwh(10, 8_000) == 13
    assert break_even_discharge_price_cents_per_kwh(0, 8_500) == 0
    assert break_even_discharge_price_cents_per_kwh(10, 10_000) == 10


def test_charge_energy_for_target_rounds_up() -> None:
    assert charge_energy_for_target_discharge_wh(8_500, 8_500) == 10_000
    assert charge_energy_for_target_discharge_wh(1_000, 3_333) == 3_001
    assert charge_energy_for_target_discharge_wh(0, 8_500) == 0


def test_spread_capture_and_unknown() -> None:
    assert spread_capture_bp(12, 20) == 6_000
    assert spread_capture_bp(20, 20) == 10_000
    assert spread_capture_bp(0, 0) is None


def test_equivalent_full_cycles_and_unrated() -> None:
    assert equivalent_full_cycles(250_000, 10_000) == 25
    assert equivalent_full_cycles(9_999, 10_000) == 0
    assert equivalent_full_cycles(100, 0) is None


def test_wear_cost_per_cycle_and_unrated() -> None:
    assert wear_cost_per_cycle_cents(5_000_000, 6_000) == 833
    assert wear_cost_per_cycle_cents(100, 0) is None


def test_net_margin_after_wear_and_fees_is_signed() -> None:
    assert net_margin_cents(212, 80, 50, 10) == 72
    assert net_margin_cents(100, 80, 50, 10) == -40


def test_margin_per_kwh_truncates_toward_zero() -> None:
    assert margin_per_discharged_kwh_cents(72, 8_500) == 8
    assert margin_per_discharged_kwh_cents(-72, 8_500) == -8
    assert margin_per_discharged_kwh_cents(-1, 3_000) == 0
    assert margin_per_discharged_kwh_cents(72, 0) is None


def test_efficiencies_outside_bp_are_refused() -> None:
    refuses(lambda: discharged_wh(1_000, 10_001))
    refuses(lambda: arbitrage_round_trip_loss_wh(1_000, -1))
    refuses(lambda: gross_margin_cents(1_000, 8, 25, 10_001))
    refuses(lambda: spread_capture_bp(21, 20))


def test_zero_efficiency_where_energy_must_return_is_refused() -> None:
    refuses(lambda: break_even_discharge_price_cents_per_kwh(8, 0))
    refuses(lambda: charge_energy_for_target_discharge_wh(1_000, 0))
    refuses(lambda: break_even_discharge_price_cents_per_kwh(8, 10_001))


def test_negative_energy_prices_and_money_are_refused() -> None:
    refuses(lambda: price_spread_cents_per_kwh(-1, 25))
    refuses(lambda: charge_cost_cents(-1, 8))
    refuses(lambda: discharge_revenue_cents(1_000, -1))
    refuses(lambda: equivalent_full_cycles(-1, 10_000))
    refuses(lambda: wear_cost_per_cycle_cents(-1, 6_000))
    refuses(lambda: net_margin_cents(212, 80, -1, 10))
    refuses(lambda: margin_per_discharged_kwh_cents(72, -1))
