"""Horizon profile exact values, boundaries and refusals."""

from solarline.horizon_profile_math import (
    horizon_profile_area_capacity_watts,
    horizon_profile_cost_per_kw_cents,
    horizon_profile_days_to_threshold,
    horizon_profile_energy_after_loss_wh,
    horizon_profile_gross_required_watts,
    horizon_profile_headroom_watts,
    horizon_profile_interval_days,
    horizon_profile_loss_wh,
    horizon_profile_payback_months,
    horizon_profile_share_loss_bp,
    horizon_profile_units_required,
    horizon_profile_utilisation_bp,
)
from tests.conftest import refuses


def test_horizon_profile_capacity_and_share() -> None:
    assert horizon_profile_headroom_watts(9_000, 5_200, 800) == 3_000
    assert horizon_profile_headroom_watts(5_000, 5_000, 0) == 0
    assert horizon_profile_headroom_watts(4_000, 4_300, 200) == -500
    refuses(lambda: horizon_profile_headroom_watts(-1, 0, 0))
    assert horizon_profile_utilisation_bp(2_500, 10_000) == 2_500
    assert horizon_profile_utilisation_bp(10_000, 10_000) == 10_000
    assert horizon_profile_utilisation_bp(0, 0) is None
    assert horizon_profile_utilisation_bp(1, 3) == 3_333
    refuses(lambda: horizon_profile_utilisation_bp(10_001, 10_000))
    assert horizon_profile_units_required(10_000, 450) == 23
    assert horizon_profile_units_required(9_000, 450) == 20
    assert horizon_profile_units_required(0, 450) == 0
    assert horizon_profile_units_required(1, 450) == 1
    refuses(lambda: horizon_profile_units_required(100, 0))


def test_horizon_profile_energy_and_timing() -> None:
    assert horizon_profile_energy_after_loss_wh(10_000, 250) == 9_750
    assert horizon_profile_energy_after_loss_wh(3_333, 1_000) == 2_999
    assert horizon_profile_energy_after_loss_wh(0, 5_000) == 0
    assert horizon_profile_energy_after_loss_wh(5_000, 10_000) == 0
    refuses(lambda: horizon_profile_energy_after_loss_wh(100, 10_001))
    assert horizon_profile_loss_wh(10_000, 250) == 250
    assert horizon_profile_loss_wh(3_333, 1_000) == 333
    assert horizon_profile_loss_wh(0, 5_000) == 0
    refuses(lambda: horizon_profile_loss_wh(-100, 250))
    assert horizon_profile_days_to_threshold(200, 500, 10) == 30
    assert horizon_profile_days_to_threshold(205, 500, 10) == 30
    assert horizon_profile_days_to_threshold(500, 500, 10) == 0
    assert horizon_profile_days_to_threshold(0, 1, 10) == 1
    refuses(lambda: horizon_profile_days_to_threshold(200, 500, 0))


def test_horizon_profile_cost_and_area() -> None:
    assert horizon_profile_interval_days(10, 150) == 15
    assert horizon_profile_interval_days(20, 150) == 7
    assert horizon_profile_interval_days(200, 150) == 0
    refuses(lambda: horizon_profile_interval_days(0, 150))
    assert horizon_profile_cost_per_kw_cents(300_000, 15_000) == 20_000
    assert horizon_profile_cost_per_kw_cents(100_001, 3) == 33_333_667
    assert horizon_profile_cost_per_kw_cents(0, 15_000) == 0
    refuses(lambda: horizon_profile_cost_per_kw_cents(100, 0))
    assert horizon_profile_area_capacity_watts(500, 210) == 105_000
    assert horizon_profile_area_capacity_watts(333, 190) == 63_270
    assert horizon_profile_area_capacity_watts(0, 210) == 0
    refuses(lambda: horizon_profile_area_capacity_watts(-1, 210))


def test_horizon_profile_loss_and_payback() -> None:
    assert horizon_profile_share_loss_bp(25, 100, 8_000) == 2_000
    assert horizon_profile_share_loss_bp(100, 100, 8_000) == 8_000
    assert horizon_profile_share_loss_bp(0, 0, 8_000) is None
    assert horizon_profile_share_loss_bp(1, 3, 10_000) == 3_333
    refuses(lambda: horizon_profile_share_loss_bp(101, 100, 8_000))
    assert horizon_profile_gross_required_watts(9_750, 250) == 10_000
    assert horizon_profile_gross_required_watts(9_000, 1_000) == 10_000
    assert horizon_profile_gross_required_watts(0, 5_000) == 0
    refuses(lambda: horizon_profile_gross_required_watts(100, 10_000))
    assert horizon_profile_payback_months(120_000, 10_000) == 12
    assert horizon_profile_payback_months(100_001, 10_000) == 11
    assert horizon_profile_payback_months(0, 10_000) == 0
    refuses(lambda: horizon_profile_payback_months(100, 0))
