"""Exact-value, boundary and refusal tests for tracker arithmetic."""

import pytest

from solarline import errors
from solarline.tracker_math import (
    backtracking_angle_millidegrees,
    motor_energy_wh,
    row_pitch_mm,
    tracker_gain_wh,
    usable_rotation_range_millidegrees,
    wind_stow_angle_millidegrees,
)


def test_usable_range_reserves_margin_at_both_ends() -> None:
    assert usable_rotation_range_millidegrees(60_000, 5_000) == 110_000


def test_usable_range_boundaries() -> None:
    assert usable_rotation_range_millidegrees(90_000, 0) == 180_000
    assert usable_rotation_range_millidegrees(1, 0) == 2
    assert usable_rotation_range_millidegrees(60_000, 59_999) == 2


def test_usable_range_refusals() -> None:
    with pytest.raises(errors.InputError):
        usable_rotation_range_millidegrees(60_000, 60_000)
    with pytest.raises(errors.InputError):
        usable_rotation_range_millidegrees(60_000, 60_001)
    with pytest.raises(errors.InputError):
        usable_rotation_range_millidegrees(0, 0)
    with pytest.raises(errors.InputError):
        usable_rotation_range_millidegrees(90_001, 0)
    with pytest.raises(errors.InputError):
        usable_rotation_range_millidegrees(60_000, -1)


def test_backtracking_reduces_magnitude_by_half_coverage() -> None:
    assert backtracking_angle_millidegrees(60_000, 5_000) == 45_000
    assert backtracking_angle_millidegrees(60_000, 2_000) == 54_000


def test_backtracking_preserves_sign_and_floors() -> None:
    assert backtracking_angle_millidegrees(-45_000, 4_000) == -36_000
    assert backtracking_angle_millidegrees(33_333, 3_333) == 27_779


def test_backtracking_boundaries() -> None:
    assert backtracking_angle_millidegrees(60_000, 0) == 60_000
    assert backtracking_angle_millidegrees(60_000, 10_000) == 30_000
    assert backtracking_angle_millidegrees(0, 5_000) == 0
    assert backtracking_angle_millidegrees(-90_000, 10_000) == -45_000


def test_backtracking_refusals() -> None:
    with pytest.raises(errors.InputError):
        backtracking_angle_millidegrees(90_001, 5_000)
    with pytest.raises(errors.InputError):
        backtracking_angle_millidegrees(-90_001, 5_000)
    with pytest.raises(errors.InputError):
        backtracking_angle_millidegrees(60_000, 10_001)
    with pytest.raises(errors.InputError):
        backtracking_angle_millidegrees(60_000, -1)


def test_wind_stow_threshold_is_inclusive() -> None:
    assert wind_stow_angle_millidegrees(14_999, 15_000, 40_000, 5_000) == 40_000
    assert wind_stow_angle_millidegrees(15_000, 15_000, 40_000, 5_000) == 5_000
    assert wind_stow_angle_millidegrees(30_000, 15_000, 40_000, 5_000) == 5_000
    assert wind_stow_angle_millidegrees(0, 15_000, -40_000, 0) == -40_000


def test_wind_stow_refusals() -> None:
    with pytest.raises(errors.InputError):
        wind_stow_angle_millidegrees(-1, 15_000, 40_000, 5_000)
    with pytest.raises(errors.InputError):
        wind_stow_angle_millidegrees(10_000, 0, 40_000, 5_000)
    with pytest.raises(errors.InputError):
        wind_stow_angle_millidegrees(0, 15_000, 40_000, 90_001)
    with pytest.raises(errors.InputError):
        wind_stow_angle_millidegrees(0, 15_000, -90_001, 5_000)


def test_motor_energy_exact_and_rounded_up() -> None:
    assert motor_energy_wh(50, 96, 10, 365) == 4_867
    assert motor_energy_wh(10, 1, 1, 1) == 1
    assert motor_energy_wh(3_600, 1, 1, 1) == 1


def test_motor_energy_zero_moves_is_zero() -> None:
    assert motor_energy_wh(50, 0, 10, 365) == 0


def test_motor_energy_refusals() -> None:
    with pytest.raises(errors.InputError):
        motor_energy_wh(0, 96, 10, 365)
    with pytest.raises(errors.InputError):
        motor_energy_wh(50, -1, 10, 365)
    with pytest.raises(errors.InputError):
        motor_energy_wh(50, 96, 0, 365)
    with pytest.raises(errors.InputError):
        motor_energy_wh(50, 96, 10, 0)


def test_tracker_gain_exact_and_floored() -> None:
    assert tracker_gain_wh(400_000, 2_500) == 100_000
    assert tracker_gain_wh(333, 3_333) == 110
    assert tracker_gain_wh(0, 2_500) == 0
    assert tracker_gain_wh(400_000, 0) == 0
    assert tracker_gain_wh(400_000, 5_000) == 200_000


def test_tracker_gain_refusals() -> None:
    with pytest.raises(errors.InputError):
        tracker_gain_wh(-1, 2_500)
    with pytest.raises(errors.InputError):
        tracker_gain_wh(400_000, 5_001)
    with pytest.raises(errors.InputError):
        tracker_gain_wh(400_000, -1)


def test_row_pitch_exact_and_rounded_up() -> None:
    assert row_pitch_mm(2_000, 5_000) == 4_000
    assert row_pitch_mm(2_001, 3_333) == 6_004
    assert row_pitch_mm(2_000, 10_000) == 2_000


def test_row_pitch_refusals() -> None:
    with pytest.raises(errors.InputError):
        row_pitch_mm(0, 5_000)
    with pytest.raises(errors.InputError):
        row_pitch_mm(2_000, 0)
    with pytest.raises(errors.InputError):
        row_pitch_mm(2_000, 10_001)
