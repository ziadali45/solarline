"""Yield arithmetic exactness and refusals."""

import pytest

from solarline import errors
from solarline.yield_math import (
    annual_yield_wh,
    apply_loss_bp,
    area_needed_m2,
    capacity_factor_bp,
    co2_avoided_grams,
    degraded_yield_wh,
    lifetime_yield_wh,
    panels_needed,
    performance_ratio_bp,
)


def test_annual_yield_applies_both_losses() -> None:
    # 10 kW at 1500 Wh/W gross 15,000,000 Wh; 10% shading, 14% system.
    assert annual_yield_wh(10000, 1500, 1000, 1400) == 11_610_000


def test_loss_truncates_never_rounds_up() -> None:
    assert apply_loss_bp(101, 5000) == 50
    assert apply_loss_bp(100, 10000) == 0


def test_performance_ratio_exact() -> None:
    assert performance_ratio_bp(11610, 12000) == 9675
    with pytest.raises(errors.InputError):
        performance_ratio_bp(100, 0)


def test_capacity_factor() -> None:
    # 11,610 kWh from 10 kW over 8760 h is about 13.25 percent.
    assert capacity_factor_bp(11_610_000, 10000) == 1325


def test_degradation_compounds() -> None:
    assert degraded_yield_wh(10000, 50, 1) == 10000
    assert degraded_yield_wh(10000, 50, 3) == 9900
    assert lifetime_yield_wh(10000, 0, 25) == 250000


def test_co2_and_sizing() -> None:
    assert co2_avoided_grams(11_610_000, 450) == 5_224_500
    assert panels_needed(10000, 550) == 19
    assert panels_needed(10450, 550) == 19
    assert area_needed_m2(19, 22700) == 44


def test_negative_inputs_refused() -> None:
    for call in (
        lambda: annual_yield_wh(-1, 1500, 0, 0),
        lambda: apply_loss_bp(100, 10001),
        lambda: degraded_yield_wh(100, 50, 0),
        lambda: panels_needed(100, 0),
    ):
        with pytest.raises(errors.InputError):
            call()
