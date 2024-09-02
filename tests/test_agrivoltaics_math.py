"""Exact-value, boundary and refusal tests for agrivoltaics maths."""

import pytest

from solarline import errors
from solarline.agrivoltaics_math import (
    crop_shading_fraction_bp,
    crop_yield_under_panels_grams,
    irrigation_saving_litres,
    land_equivalent_ratio_bp,
    panel_clearance_mm,
    usable_crop_area_mm2,
)


def test_shading_fraction_exact_and_floored() -> None:
    assert crop_shading_fraction_bp(3_000_000, 10_000_000) == 3_000
    assert crop_shading_fraction_bp(1, 3) == 3_333


def test_shading_fraction_boundaries() -> None:
    assert crop_shading_fraction_bp(0, 10_000_000) == 0
    assert crop_shading_fraction_bp(10_000_000, 10_000_000) == 10_000


def test_shading_fraction_refusals() -> None:
    with pytest.raises(errors.InputError):
        crop_shading_fraction_bp(10_000_001, 10_000_000)
    with pytest.raises(errors.InputError):
        crop_shading_fraction_bp(3_000_000, 0)
    with pytest.raises(errors.InputError):
        crop_shading_fraction_bp(-1, 10_000_000)


def test_land_equivalent_ratio_sums_both_ratios() -> None:
    assert land_equivalent_ratio_bp(8_000, 7_000) == 15_000
    assert land_equivalent_ratio_bp(5_000, 5_000) == 10_000


def test_land_equivalent_ratio_boundaries_and_refusals() -> None:
    assert land_equivalent_ratio_bp(0, 0) == 0
    assert land_equivalent_ratio_bp(10_000, 10_000) == 20_000
    with pytest.raises(errors.InputError):
        land_equivalent_ratio_bp(10_001, 7_000)
    with pytest.raises(errors.InputError):
        land_equivalent_ratio_bp(8_000, -1)


def test_panel_clearance_exact_and_zero_boundary() -> None:
    assert panel_clearance_mm(2_500, 1_200, 300) == 1_000
    assert panel_clearance_mm(1_500, 1_200, 300) == 0
    assert panel_clearance_mm(2_500, 0, 0) == 2_500


def test_panel_clearance_refusals() -> None:
    with pytest.raises(errors.InputError):
        panel_clearance_mm(1_499, 1_200, 300)
    with pytest.raises(errors.InputError):
        panel_clearance_mm(0, 0, 0)
    with pytest.raises(errors.InputError):
        panel_clearance_mm(2_500, -1, 300)
    with pytest.raises(errors.InputError):
        panel_clearance_mm(2_500, 1_200, -1)


def test_irrigation_saving_exact_and_floored() -> None:
    assert irrigation_saving_litres(100_000, 3_000, 2_000) == 6_000
    assert irrigation_saving_litres(999, 3_333, 3_333) == 110


def test_irrigation_saving_boundaries_and_refusals() -> None:
    assert irrigation_saving_litres(100_000, 0, 2_000) == 0
    assert irrigation_saving_litres(100_000, 3_000, 0) == 0
    assert irrigation_saving_litres(100_000, 10_000, 10_000) == 100_000
    assert irrigation_saving_litres(0, 3_000, 2_000) == 0
    with pytest.raises(errors.InputError):
        irrigation_saving_litres(-1, 3_000, 2_000)
    with pytest.raises(errors.InputError):
        irrigation_saving_litres(100_000, 10_001, 2_000)


def test_crop_yield_under_panels_exact() -> None:
    assert crop_yield_under_panels_grams(100_000, 3_000, 5_000) == 85_000
    assert crop_yield_under_panels_grams(99_999, 3_333, 0) == 66_669


def test_crop_yield_boundaries() -> None:
    assert crop_yield_under_panels_grams(100_000, 0, 0) == 100_000
    assert crop_yield_under_panels_grams(100_000, 3_000, 10_000) == 100_000
    assert crop_yield_under_panels_grams(100_000, 10_000, 0) == 0
    assert crop_yield_under_panels_grams(0, 3_000, 5_000) == 0


def test_crop_yield_refusals() -> None:
    with pytest.raises(errors.InputError):
        crop_yield_under_panels_grams(-1, 3_000, 5_000)
    with pytest.raises(errors.InputError):
        crop_yield_under_panels_grams(100_000, 10_001, 5_000)
    with pytest.raises(errors.InputError):
        crop_yield_under_panels_grams(100_000, 3_000, -1)


def test_usable_crop_area_exact_and_zero_boundary() -> None:
    assert usable_crop_area_mm2(10_000_000, 3_000_000, 1_000_000) == 6_000_000
    assert usable_crop_area_mm2(10_000_000, 9_000_000, 1_000_000) == 0
    assert usable_crop_area_mm2(10_000_000, 0, 0) == 10_000_000


def test_usable_crop_area_refusals() -> None:
    with pytest.raises(errors.InputError):
        usable_crop_area_mm2(10_000_000, 9_000_001, 1_000_000)
    with pytest.raises(errors.InputError):
        usable_crop_area_mm2(0, 0, 0)
    with pytest.raises(errors.InputError):
        usable_crop_area_mm2(10_000_000, -1, 0)
    with pytest.raises(errors.InputError):
        usable_crop_area_mm2(10_000_000, 0, -1)
