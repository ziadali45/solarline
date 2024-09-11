"""Exact-value, boundary and refusal tests for bifacial arithmetic."""

import pytest

from solarline import errors
from solarline.bifacial_math import (
    albedo_after_soiling_bp,
    bifacial_yield_wh,
    elevated_racking_gain_bp,
    mismatch_loss_bp,
    rear_irradiance_w_per_m2,
    rear_side_gain_bp,
)


def test_rear_side_gain_multiplies_three_shares() -> None:
    assert rear_side_gain_bp(3_000, 8_000, 5_000) == 1_200
    assert rear_side_gain_bp(2_500, 7_000, 4_000) == 700


def test_rear_side_gain_zero_and_ceiling_boundaries() -> None:
    assert rear_side_gain_bp(0, 8_000, 5_000) == 0
    assert rear_side_gain_bp(3_000, 0, 5_000) == 0
    assert rear_side_gain_bp(3_000, 8_000, 0) == 0
    assert rear_side_gain_bp(10_000, 5_000, 10_000) == 5_000


def test_rear_side_gain_refusals() -> None:
    with pytest.raises(errors.InputError):
        rear_side_gain_bp(10_000, 10_000, 10_000)
    with pytest.raises(errors.InputError):
        rear_side_gain_bp(10_001, 8_000, 5_000)
    with pytest.raises(errors.InputError):
        rear_side_gain_bp(3_000, -1, 5_000)
    with pytest.raises(errors.InputError):
        rear_side_gain_bp(3_000, 8_000, 10_001)


def test_bifacial_yield_adds_gain_to_front() -> None:
    assert bifacial_yield_wh(500_000, 1_200) == 560_000
    assert bifacial_yield_wh(333, 333) == 344


def test_bifacial_yield_boundaries() -> None:
    assert bifacial_yield_wh(500_000, 0) == 500_000
    assert bifacial_yield_wh(0, 1_200) == 0
    assert bifacial_yield_wh(500_000, 5_000) == 750_000


def test_bifacial_yield_refusals() -> None:
    with pytest.raises(errors.InputError):
        bifacial_yield_wh(-1, 1_200)
    with pytest.raises(errors.InputError):
        bifacial_yield_wh(500_000, 5_001)
    with pytest.raises(errors.InputError):
        bifacial_yield_wh(500_000, -1)


def test_rear_irradiance_exact_and_floored() -> None:
    assert rear_irradiance_w_per_m2(1_000, 3_000, 5_000) == 150
    assert rear_irradiance_w_per_m2(999, 3_333, 3_333) == 110


def test_rear_irradiance_boundaries_and_refusals() -> None:
    assert rear_irradiance_w_per_m2(0, 3_000, 5_000) == 0
    assert rear_irradiance_w_per_m2(1_000, 0, 5_000) == 0
    assert rear_irradiance_w_per_m2(1_000, 10_000, 10_000) == 1_000
    with pytest.raises(errors.InputError):
        rear_irradiance_w_per_m2(-1, 3_000, 5_000)
    with pytest.raises(errors.InputError):
        rear_irradiance_w_per_m2(1_000, 10_001, 5_000)


def test_elevated_racking_gain_scales_then_saturates() -> None:
    assert elevated_racking_gain_bp(1_000, 2_000, 800) == 400
    assert elevated_racking_gain_bp(2_000, 2_000, 800) == 800
    assert elevated_racking_gain_bp(3_000, 2_000, 800) == 800
    assert elevated_racking_gain_bp(333, 1_000, 777) == 258


def test_elevated_racking_gain_boundaries_and_refusals() -> None:
    assert elevated_racking_gain_bp(0, 2_000, 800) == 0
    assert elevated_racking_gain_bp(1_000, 2_000, 0) == 0
    with pytest.raises(errors.InputError):
        elevated_racking_gain_bp(-1, 2_000, 800)
    with pytest.raises(errors.InputError):
        elevated_racking_gain_bp(1_000, 0, 800)
    with pytest.raises(errors.InputError):
        elevated_racking_gain_bp(1_000, 2_000, 5_001)


def test_mismatch_loss_scales_spread_by_coupling() -> None:
    assert mismatch_loss_bp(1_000, 5_000, 20) == 500
    assert mismatch_loss_bp(333, 3_333, 2) == 110


def test_mismatch_loss_boundaries_and_refusals() -> None:
    assert mismatch_loss_bp(1_000, 5_000, 1) == 0
    assert mismatch_loss_bp(0, 5_000, 20) == 0
    assert mismatch_loss_bp(1_000, 0, 20) == 0
    assert mismatch_loss_bp(10_000, 10_000, 20) == 10_000
    with pytest.raises(errors.InputError):
        mismatch_loss_bp(10_001, 5_000, 20)
    with pytest.raises(errors.InputError):
        mismatch_loss_bp(1_000, 5_000, 0)


def test_albedo_after_soiling_exact_and_floored() -> None:
    assert albedo_after_soiling_bp(4_000, 2_500) == 3_000
    assert albedo_after_soiling_bp(3_333, 3_333) == 2_222


def test_albedo_after_soiling_boundaries_and_refusals() -> None:
    assert albedo_after_soiling_bp(4_000, 0) == 4_000
    assert albedo_after_soiling_bp(4_000, 10_000) == 0
    assert albedo_after_soiling_bp(0, 2_500) == 0
    with pytest.raises(errors.InputError):
        albedo_after_soiling_bp(10_001, 2_500)
    with pytest.raises(errors.InputError):
        albedo_after_soiling_bp(4_000, -1)
