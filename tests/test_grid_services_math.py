"""Exact-value and refusal tests for grid services arithmetic."""

from __future__ import annotations

from solarline.grid_services_math import (
    ancillary_energy_revenue_cents,
    availability_payment_cents,
    capacity_market_revenue_cents,
    derating_adjusted_capacity_w,
    droop_response_w,
    frequency_response_revenue_cents,
    net_grid_services_revenue_cents,
    net_revenue_per_kw_cents,
    penalty_share_bp,
    performance_factor_bp,
    qualification_margin_w,
    required_headroom_w,
    response_energy_wh,
    shortfall_penalty_cents,
    stacking_revenue_cents,
    state_of_charge_needed_bp,
)
from tests.conftest import refuses


def test_market_revenues_floor() -> None:
    assert frequency_response_revenue_cents(5_000, 40, 100) == 20_000
    assert frequency_response_revenue_cents(1_500, 33, 1) == 49
    assert capacity_market_revenue_cents(5_000, 800, 12) == 48_000
    assert ancillary_energy_revenue_cents(2_000_000, 25) == 50_000
    assert ancillary_energy_revenue_cents(1_500, 33) == 49
    assert stacking_revenue_cents(20_000, 48_000, 50_000) == 118_000
    refuses(lambda: frequency_response_revenue_cents(-1, 40, 100))
    refuses(lambda: capacity_market_revenue_cents(5_000, 800, 0))
    refuses(lambda: capacity_market_revenue_cents(5_000, 800, 61))
    refuses(lambda: stacking_revenue_cents(20_000, -1, 50_000))


def test_availability_and_performance() -> None:
    assert availability_payment_cents(4_000, 5_000, 10_000) == 8_000
    assert availability_payment_cents(5_000, 5_000, 10_000) == 10_000
    assert availability_payment_cents(0, 0, 10_000) is None
    assert performance_factor_bp(4_500, 5_000) == 9_000
    assert performance_factor_bp(5_500, 5_000) == 11_000
    assert performance_factor_bp(4_500, 0) is None
    refuses(lambda: availability_payment_cents(6_000, 5_000, 10_000))
    refuses(lambda: performance_factor_bp(-1, 5_000))


def test_shortfall_penalty_rounds_up() -> None:
    assert shortfall_penalty_cents(5_000, 4_000, 600) == 600
    assert shortfall_penalty_cents(5_000, 5_000, 600) == 0
    assert shortfall_penalty_cents(5_000, 6_000, 600) == 0
    assert shortfall_penalty_cents(1_001, 0, 333) == 334
    assert penalty_share_bp(600, 100_000) == 60
    assert penalty_share_bp(120_000, 100_000) == 12_000
    assert penalty_share_bp(600, 0) is None
    refuses(lambda: shortfall_penalty_cents(-1, 4_000, 600))
    refuses(lambda: penalty_share_bp(600, -1))


def test_net_revenue_is_signed() -> None:
    assert net_grid_services_revenue_cents(100_000, 600, 400) == 99_000
    assert net_grid_services_revenue_cents(1_000, 600, 900) == -500
    assert net_revenue_per_kw_cents(99_000, 0, 5_000) == 19_800
    assert net_revenue_per_kw_cents(10_000, 15_000, 5_000) == -1_000
    assert net_revenue_per_kw_cents(0, 10_000, 3_000) == -3_333
    assert net_revenue_per_kw_cents(99_000, 0, 0) is None
    refuses(lambda: net_grid_services_revenue_cents(100_000, -1, 400))
    refuses(lambda: net_revenue_per_kw_cents(99_000, 0, -1))


def test_response_energy_headroom_and_storage() -> None:
    assert response_energy_wh(5_000, 30) == 2_500
    assert response_energy_wh(1_000, 1) == 16
    assert required_headroom_w(5_000, 1_000) == 5_500
    assert required_headroom_w(3, 3_333) == 4
    assert required_headroom_w(5_000, 0) == 5_000
    assert state_of_charge_needed_bp(8_000, 10_000) == 8_000
    assert state_of_charge_needed_bp(0, 0) is None
    refuses(lambda: response_energy_wh(5_000, -1))
    refuses(lambda: required_headroom_w(5_000, 10_001))
    refuses(lambda: state_of_charge_needed_bp(11_000, 10_000))


def test_derating_qualification_and_droop() -> None:
    assert derating_adjusted_capacity_w(10_000, 1_000) == 9_000
    assert derating_adjusted_capacity_w(10_000, 10_000) == 0
    assert qualification_margin_w(6_000, 5_000) == 1_000
    assert qualification_margin_w(4_000, 5_000) == -1_000
    assert droop_response_w(500, 2_000) == 1_000
    assert droop_response_w(-500, 2_000) == -1_000
    assert droop_response_w(-1, 1_500) == -1
    assert droop_response_w(0, 2_000) == 0
    refuses(lambda: derating_adjusted_capacity_w(10_000, 10_001))
    refuses(lambda: qualification_margin_w(-1, 5_000))
    refuses(lambda: droop_response_w(5_001, 2_000))
    refuses(lambda: droop_response_w(-5_001, 2_000))


def test_zero_inputs_are_exact_not_refused() -> None:
    assert frequency_response_revenue_cents(0, 40, 100) == 0
    assert frequency_response_revenue_cents(5_000, 40, 0) == 0
    assert capacity_market_revenue_cents(0, 800, 12) == 0
    assert ancillary_energy_revenue_cents(0, 25) == 0
    assert availability_payment_cents(0, 5_000, 10_000) == 0
    assert performance_factor_bp(0, 5_000) == 0
    assert response_energy_wh(0, 30) == 0
    assert required_headroom_w(0, 1_000) == 0
    assert derating_adjusted_capacity_w(0, 1_000) == 0
