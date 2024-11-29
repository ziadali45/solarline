"""Parabolic trough exact values, boundaries and refusals."""

from solarline.parabolic_trough_math import (
    parabolic_trough_area_capacity_watts,
    parabolic_trough_cost_per_kw_cents,
    parabolic_trough_days_to_threshold,
    parabolic_trough_energy_after_loss_wh,
    parabolic_trough_gross_required_watts,
    parabolic_trough_headroom_watts,
    parabolic_trough_interval_days,
    parabolic_trough_loss_wh,
    parabolic_trough_payback_months,
    parabolic_trough_share_loss_bp,
    parabolic_trough_units_required,
    parabolic_trough_utilisation_bp,
)
from tests.conftest import refuses


def test_parabolic_trough_capacity_and_share() -> None:
    assert parabolic_trough_headroom_watts(9_000, 5_200, 800) == 3_000
    assert parabolic_trough_headroom_watts(5_000, 5_000, 0) == 0
    assert parabolic_trough_headroom_watts(4_000, 4_300, 200) == -500
    refuses(lambda: parabolic_trough_headroom_watts(-1, 0, 0))
    assert parabolic_trough_utilisation_bp(2_500, 10_000) == 2_500
    assert parabolic_trough_utilisation_bp(10_000, 10_000) == 10_000
    assert parabolic_trough_utilisation_bp(0, 0) is None
    assert parabolic_trough_utilisation_bp(1, 3) == 3_333
    refuses(lambda: parabolic_trough_utilisation_bp(10_001, 10_000))
    assert parabolic_trough_units_required(10_000, 450) == 23
    assert parabolic_trough_units_required(9_000, 450) == 20
    assert parabolic_trough_units_required(0, 450) == 0
    assert parabolic_trough_units_required(1, 450) == 1
    refuses(lambda: parabolic_trough_units_required(100, 0))


def test_parabolic_trough_energy_and_timing() -> None:
    assert parabolic_trough_energy_after_loss_wh(10_000, 250) == 9_750
    assert parabolic_trough_energy_after_loss_wh(3_333, 1_000) == 2_999
    assert parabolic_trough_energy_after_loss_wh(0, 5_000) == 0
    assert parabolic_trough_energy_after_loss_wh(5_000, 10_000) == 0
    refuses(lambda: parabolic_trough_energy_after_loss_wh(100, 10_001))
    assert parabolic_trough_loss_wh(10_000, 250) == 250
    assert parabolic_trough_loss_wh(3_333, 1_000) == 333
    assert parabolic_trough_loss_wh(0, 5_000) == 0
    refuses(lambda: parabolic_trough_loss_wh(-100, 250))
    assert parabolic_trough_days_to_threshold(200, 500, 10) == 30
    assert parabolic_trough_days_to_threshold(205, 500, 10) == 30
    assert parabolic_trough_days_to_threshold(500, 500, 10) == 0
    assert parabolic_trough_days_to_threshold(0, 1, 10) == 1
    refuses(lambda: parabolic_trough_days_to_threshold(200, 500, 0))


def test_parabolic_trough_cost_and_area() -> None:
    assert parabolic_trough_interval_days(10, 150) == 15
    assert parabolic_trough_interval_days(20, 150) == 7
    assert parabolic_trough_interval_days(200, 150) == 0
    refuses(lambda: parabolic_trough_interval_days(0, 150))
    assert parabolic_trough_cost_per_kw_cents(300_000, 15_000) == 20_000
    assert parabolic_trough_cost_per_kw_cents(100_001, 3) == 33_333_667
    assert parabolic_trough_cost_per_kw_cents(0, 15_000) == 0
    refuses(lambda: parabolic_trough_cost_per_kw_cents(100, 0))
    assert parabolic_trough_area_capacity_watts(500, 210) == 105_000
    assert parabolic_trough_area_capacity_watts(333, 190) == 63_270
    assert parabolic_trough_area_capacity_watts(0, 210) == 0
    refuses(lambda: parabolic_trough_area_capacity_watts(-1, 210))


def test_parabolic_trough_loss_and_payback() -> None:
    assert parabolic_trough_share_loss_bp(25, 100, 8_000) == 2_000
    assert parabolic_trough_share_loss_bp(100, 100, 8_000) == 8_000
    assert parabolic_trough_share_loss_bp(0, 0, 8_000) is None
    assert parabolic_trough_share_loss_bp(1, 3, 10_000) == 3_333
    refuses(lambda: parabolic_trough_share_loss_bp(101, 100, 8_000))
    assert parabolic_trough_gross_required_watts(9_750, 250) == 10_000
    assert parabolic_trough_gross_required_watts(9_000, 1_000) == 10_000
    assert parabolic_trough_gross_required_watts(0, 5_000) == 0
    refuses(lambda: parabolic_trough_gross_required_watts(100, 10_000))
    assert parabolic_trough_payback_months(120_000, 10_000) == 12
    assert parabolic_trough_payback_months(100_001, 10_000) == 11
    assert parabolic_trough_payback_months(0, 10_000) == 0
    refuses(lambda: parabolic_trough_payback_months(100, 0))
