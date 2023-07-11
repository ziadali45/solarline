"""Exact-value and refusal tests for solar geometry arithmetic."""

from __future__ import annotations

import pytest

from solarline.errors import InputError
from solarline.geometry_math import (
    albedo_contribution_bp,
    azimuth_deviation_loss_bp,
    bifacial_gain_bp,
    combined_orientation_loss_bp,
    east_west_split_yield_share_bp,
    ground_coverage_ratio_bp,
    horizon_obstruction_loss_bp,
    inter_row_shading_loss_bp,
    panel_footprint_depth_mm,
    panel_top_height_mm,
    parapet_shading_loss_bp,
    roof_cols_fit,
    roof_rows_fit,
    roof_usable_panels,
    row_spacing_mm,
    shadow_length_mm,
    snow_shedding_angle_adequacy_bp,
    tilt_deviation_loss_bp,
    tracker_rotation_gain_bp,
)


def test_tilt_deviation_loss_is_quadratic() -> None:
    assert tilt_deviation_loss_bp(30, 30) == 0
    assert tilt_deviation_loss_bp(21, 30) == 100
    assert tilt_deviation_loss_bp(60, 30) == 1111
    assert tilt_deviation_loss_bp(0, 90) == 10000


def test_azimuth_deviation_loss_reaches_whole_when_reversed() -> None:
    assert azimuth_deviation_loss_bp(0) == 0
    assert azimuth_deviation_loss_bp(18) == 100
    assert azimuth_deviation_loss_bp(90) == 2500
    assert azimuth_deviation_loss_bp(180) == 10000


def test_combined_orientation_loss_compounds() -> None:
    assert combined_orientation_loss_bp(30, 30, 0) == 0
    assert combined_orientation_loss_bp(21, 30, 18) == 199


def test_panel_top_height_rational_sine_model() -> None:
    assert panel_top_height_mm(2000, 0) == 0
    assert panel_top_height_mm(2000, 30) == 1111
    assert panel_top_height_mm(2000, 90) == 2000


def test_panel_footprint_depth_rational_cosine_model() -> None:
    assert panel_footprint_depth_mm(2000, 0) == 2000
    assert panel_footprint_depth_mm(2000, 30) == 1777
    assert panel_footprint_depth_mm(2000, 90) == 0


def test_shadow_length_rational_cotangent_model() -> None:
    assert shadow_length_mm(1000, 45) == 1000
    assert shadow_length_mm(1000, 30) == 2000
    assert shadow_length_mm(1000, 60) == 500
    assert shadow_length_mm(0, 30) == 0


def test_row_spacing_adds_footprint_and_shadow() -> None:
    assert row_spacing_mm(2000, 30, 30) == 3999
    assert row_spacing_mm(2000, 0, 45) == 2000


def test_ground_coverage_ratio() -> None:
    assert ground_coverage_ratio_bp(1500, 3000) == 5000
    assert ground_coverage_ratio_bp(1777, 4000) == 4442
    assert ground_coverage_ratio_bp(0, 3000) == 0


def test_roof_fit_counts_respect_setbacks_and_gaps() -> None:
    assert roof_rows_fit(6000, 1700, 300, 500) == 2
    assert roof_cols_fit(10000, 1100, 100, 500) == 7
    assert roof_usable_panels(10000, 6000, 1100, 1700, 100, 300, 500) == 14


def test_roof_too_small_after_setbacks_fits_nothing() -> None:
    assert roof_rows_fit(1000, 1700, 300, 500) == 0
    assert roof_cols_fit(2000, 1100, 100, 500) == 0
    assert roof_usable_panels(2000, 6000, 1100, 1700, 100, 300, 500) == 0


def test_parapet_shading_only_when_shadow_reaches_panels() -> None:
    assert parapet_shading_loss_bp(1000, 500, 45) == 5000
    assert parapet_shading_loss_bp(1000, 1000, 45) == 0
    assert parapet_shading_loss_bp(1000, 1500, 45) == 0
    assert parapet_shading_loss_bp(0, 0, 45) == 0


def test_horizon_obstruction_loss() -> None:
    assert horizon_obstruction_loss_bp(9, 5000) == 500
    assert horizon_obstruction_loss_bp(0, 10000) == 0
    assert horizon_obstruction_loss_bp(90, 10000) == 10000


def test_east_west_split_share_and_unknown() -> None:
    assert east_west_split_yield_share_bp(3000, 1000) == 7500
    assert east_west_split_yield_share_bp(0, 4000) == 0
    assert east_west_split_yield_share_bp(0, 0) is None


def test_tracker_bifacial_and_albedo_gains() -> None:
    assert tracker_rotation_gain_bp(60) == 3000
    assert tracker_rotation_gain_bp(45) == 2250
    assert bifacial_gain_bp(7000, 2000) == 1400
    assert albedo_contribution_bp(2000, 5000, 7000) == 700


def test_snow_shedding_adequacy() -> None:
    assert snow_shedding_angle_adequacy_bp(15, 30) == 5000
    assert snow_shedding_angle_adequacy_bp(30, 30) == 10000
    assert snow_shedding_angle_adequacy_bp(45, 30) == 10000
    assert snow_shedding_angle_adequacy_bp(0, 30) == 0


def test_inter_row_shading_loss() -> None:
    assert inter_row_shading_loss_bp(4000, 2000, 30, 30) == 0
    assert inter_row_shading_loss_bp(3999, 2000, 30, 30) == 0
    assert inter_row_shading_loss_bp(2000, 2000, 30, 30) == 4998


def test_angle_ranges_are_refused() -> None:
    with pytest.raises(InputError):
        tilt_deviation_loss_bp(91, 30)
    with pytest.raises(InputError):
        azimuth_deviation_loss_bp(181)
    with pytest.raises(InputError):
        tracker_rotation_gain_bp(61)
    with pytest.raises(InputError):
        snow_shedding_angle_adequacy_bp(30, 0)


def test_shadow_elevation_bounds_are_refused() -> None:
    with pytest.raises(InputError):
        shadow_length_mm(1000, 0)
    with pytest.raises(InputError):
        shadow_length_mm(1000, 90)
    with pytest.raises(InputError):
        shadow_length_mm(-1, 45)


def test_negative_and_zero_dimensions_are_refused() -> None:
    with pytest.raises(InputError):
        panel_top_height_mm(0, 30)
    with pytest.raises(InputError):
        roof_rows_fit(6000, 1700, -1, 500)
    with pytest.raises(InputError):
        east_west_split_yield_share_bp(-100, 100)
    with pytest.raises(InputError):
        ground_coverage_ratio_bp(1500, 0)


def test_impossible_layouts_and_shares_are_refused() -> None:
    with pytest.raises(InputError):
        ground_coverage_ratio_bp(4000, 3000)
    with pytest.raises(InputError):
        bifacial_gain_bp(10001, 2000)
    with pytest.raises(InputError):
        horizon_obstruction_loss_bp(9, 10001)
    with pytest.raises(InputError):
        inter_row_shading_loss_bp(0, 2000, 30, 30)
