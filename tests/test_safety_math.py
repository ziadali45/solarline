"""Exact-value tests for site safety arithmetic."""

import pytest

from solarline.errors import InputError
from solarline.safety_math import (
    arc_flash_boundary_mm,
    electrical_safe_distance_mm,
    fall_clearance_mm,
    heat_stress_work_rest_bp,
    incident_rate_per_100k_hours,
    ladder_angle_is_adequate,
    manual_handling_load_index_bp,
    near_miss_ratio_bp,
    permit_validity_overlap_days,
    ppe_inspection_days_remaining,
    rescue_kit_completeness_bp,
    training_expiry_days_remaining,
)


def test_fall_clearance_mm() -> None:
    assert fall_clearance_mm(1800, 900, 300, 600) == 3600
    assert fall_clearance_mm(1800, 0, 0, 0) == 1800
    with pytest.raises(InputError):
        fall_clearance_mm(0, 900, 300, 600)
    with pytest.raises(InputError):
        fall_clearance_mm(1800, 900, 300, -600)


def test_ladder_angle_is_adequate() -> None:
    assert ladder_angle_is_adequate(75, 70, 80) is True
    assert ladder_angle_is_adequate(70, 70, 80) is True
    assert ladder_angle_is_adequate(80, 70, 80) is True
    assert ladder_angle_is_adequate(69, 70, 80) is False
    assert ladder_angle_is_adequate(81, 70, 80) is False
    with pytest.raises(InputError):
        ladder_angle_is_adequate(91, 70, 80)
    with pytest.raises(InputError):
        ladder_angle_is_adequate(75, 80, 70)
    with pytest.raises(InputError):
        ladder_angle_is_adequate(-1, 70, 80)


def test_electrical_safe_distance_mm() -> None:
    assert electrical_safe_distance_mm(0) == 0
    assert electrical_safe_distance_mm(50) == 0
    assert electrical_safe_distance_mm(51) == 500
    assert electrical_safe_distance_mm(1000) == 500
    assert electrical_safe_distance_mm(1001) == 1000
    assert electrical_safe_distance_mm(11_000) == 1000
    assert electrical_safe_distance_mm(11_001) == 2000
    assert electrical_safe_distance_mm(33_000) == 2000
    assert electrical_safe_distance_mm(33_001) == 3000
    assert electrical_safe_distance_mm(132_000) == 3000
    with pytest.raises(InputError):
        electrical_safe_distance_mm(132_001)
    with pytest.raises(InputError):
        electrical_safe_distance_mm(-1)


def test_arc_flash_boundary_mm() -> None:
    assert arc_flash_boundary_mm(1000, 40_000) == 2000
    assert arc_flash_boundary_mm(1000, 10_000) == 1000
    assert arc_flash_boundary_mm(1000, 2500) == 500
    assert arc_flash_boundary_mm(1000, 0) == 0
    with pytest.raises(InputError):
        arc_flash_boundary_mm(0, 10_000)
    with pytest.raises(InputError):
        arc_flash_boundary_mm(1000, -1)


def test_ppe_inspection_days_remaining() -> None:
    assert ppe_inspection_days_remaining(180, 30) == 150
    assert ppe_inspection_days_remaining(180, 180) == 0
    assert ppe_inspection_days_remaining(180, 200) == -20
    with pytest.raises(InputError):
        ppe_inspection_days_remaining(0, 30)
    with pytest.raises(InputError):
        ppe_inspection_days_remaining(180, -1)


def test_incident_rate_per_100k_hours() -> None:
    assert incident_rate_per_100k_hours(3, 50_000) == 6
    assert incident_rate_per_100k_hours(1, 30_000) == 3
    assert incident_rate_per_100k_hours(0, 50_000) == 0
    assert incident_rate_per_100k_hours(0, 0) is None
    with pytest.raises(InputError):
        incident_rate_per_100k_hours(2, 0)
    with pytest.raises(InputError):
        incident_rate_per_100k_hours(-1, 50_000)


def test_near_miss_ratio_bp() -> None:
    assert near_miss_ratio_bp(45, 50) == 9000
    assert near_miss_ratio_bp(50, 50) == 10_000
    assert near_miss_ratio_bp(0, 0) is None
    with pytest.raises(InputError):
        near_miss_ratio_bp(51, 50)


def test_training_expiry_days_remaining() -> None:
    assert training_expiry_days_remaining(365, 100) == 265
    assert training_expiry_days_remaining(365, 365) == 0
    assert training_expiry_days_remaining(365, 400) == -35
    with pytest.raises(InputError):
        training_expiry_days_remaining(0, 100)
    with pytest.raises(InputError):
        training_expiry_days_remaining(365, -1)


def test_permit_validity_overlap_days() -> None:
    assert permit_validity_overlap_days(1, 10, 5, 15) == 6
    assert permit_validity_overlap_days(1, 5, 6, 10) == 0
    assert permit_validity_overlap_days(1, 5, 5, 9) == 1
    assert permit_validity_overlap_days(3, 3, 3, 3) == 1
    with pytest.raises(InputError):
        permit_validity_overlap_days(10, 1, 5, 15)
    with pytest.raises(InputError):
        permit_validity_overlap_days(1, 10, 15, 5)


def test_rescue_kit_completeness_bp() -> None:
    assert rescue_kit_completeness_bp(18, 20) == 9000
    assert rescue_kit_completeness_bp(20, 20) == 10_000
    assert rescue_kit_completeness_bp(0, 0) is None
    with pytest.raises(InputError):
        rescue_kit_completeness_bp(21, 20)


def test_heat_stress_work_rest_bp() -> None:
    assert heat_stress_work_rest_bp(45, 15) == 7500
    assert heat_stress_work_rest_bp(0, 60) == 0
    assert heat_stress_work_rest_bp(60, 0) == 10_000
    assert heat_stress_work_rest_bp(0, 0) is None
    with pytest.raises(InputError):
        heat_stress_work_rest_bp(-45, 15)


def test_manual_handling_load_index_bp() -> None:
    assert manual_handling_load_index_bp(25, 25) == 10_000
    assert manual_handling_load_index_bp(30, 25) == 12_000
    assert manual_handling_load_index_bp(0, 25) == 0
    with pytest.raises(InputError):
        manual_handling_load_index_bp(25, 0)
    with pytest.raises(InputError):
        manual_handling_load_index_bp(-1, 25)
