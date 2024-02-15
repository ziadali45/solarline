"""Exact-value and refusal tests for snow load and clearing arithmetic."""

from solarline.snow_math import (
    freeze_thaw_damage_index,
    panel_snow_coverage_bp,
    snow_albedo_gain_bp,
    snow_clearing_net_benefit_cents,
    snow_drift_depth_mm,
    snow_fence_reduction_bp,
    snow_load_on_tilt_kg_per_m2,
    snow_melt_water_litres,
    snow_removal_crew_size,
    snow_shedding_days,
    snow_structural_margin_bp,
    snow_yield_loss_bp,
)
from tests.conftest import refuses


def test_snow_load_eases_as_the_plane_tilts() -> None:
    assert snow_load_on_tilt_kg_per_m2(200, 300, 0) == 60
    assert snow_load_on_tilt_kg_per_m2(200, 300, 30) == 40
    assert snow_load_on_tilt_kg_per_m2(100, 200, 45) == 10
    assert snow_load_on_tilt_kg_per_m2(200, 300, 90) == 0


def test_shedding_days_halve_on_a_vertical_array() -> None:
    assert snow_shedding_days(100, 0, 10) == 10
    assert snow_shedding_days(100, 90, 10) == 5
    assert snow_shedding_days(95, 30, 10) == 8
    assert snow_shedding_days(0, 0, 0) == 0


def test_yield_loss_scales_covered_share_by_opacity() -> None:
    assert snow_yield_loss_bp(30, 100, 8_000) == 2_400
    assert snow_yield_loss_bp(100, 100, 10_000) == 10_000
    assert snow_yield_loss_bp(1, 3, 9_000) == 2_999
    assert snow_yield_loss_bp(0, 100, 9_000) == 0


def test_yield_loss_is_unknown_without_an_array() -> None:
    assert snow_yield_loss_bp(0, 0, 5_000) is None


def test_clearing_benefit_stays_signed_when_it_loses_money() -> None:
    assert snow_clearing_net_benefit_cents(50_000, 20, 600) == 400
    assert snow_clearing_net_benefit_cents(10_000, 20, 600) == -400
    assert snow_clearing_net_benefit_cents(0, 20, 0) == 0


def test_melt_water_matches_snow_mass_in_litres() -> None:
    assert snow_melt_water_litres(100, 10, 300) == 300
    assert snow_melt_water_litres(250, 40, 200) == 2_000
    assert snow_melt_water_litres(0, 10, 300) == 0


def test_drift_saturates_toward_the_obstruction_height() -> None:
    assert snow_drift_depth_mm(100, 20, 400) == 300
    assert snow_drift_depth_mm(50, 60, 300) == 275
    assert snow_drift_depth_mm(100, 0, 400) == 100


def test_panel_coverage_rises_with_retained_depth() -> None:
    assert panel_snow_coverage_bp(40, 0, 0) == 5_000
    assert panel_snow_coverage_bp(120, 0, 20) == 6_666
    assert panel_snow_coverage_bp(80, 45, 10) == 4_444
    assert panel_snow_coverage_bp(0, 0, 0) == 0


def test_structural_margin_goes_negative_over_design_load() -> None:
    assert snow_structural_margin_bp(100, 75) == 2_500
    assert snow_structural_margin_bp(100, 120) == -2_000
    assert snow_structural_margin_bp(80, 80) == 0


def test_structural_margin_is_unknown_without_a_design_load() -> None:
    assert snow_structural_margin_bp(0, 0) is None


def test_snow_fence_shelter_fades_with_distance() -> None:
    assert snow_fence_reduction_bp(1_000, 1, 5_000) == 5_000
    assert snow_fence_reduction_bp(2_000, 2, 0) == 6_666
    assert snow_fence_reduction_bp(1_000, 9, 10_000) == 909
    assert snow_fence_reduction_bp(0, 5, 5_000) == 0


def test_albedo_gain_needs_snow_bifaciality_and_ground() -> None:
    assert snow_albedo_gain_bp(8_000, 7_000, 4_000) == 560
    assert snow_albedo_gain_bp(9_000, 8_000, 5_000) == 900
    assert snow_albedo_gain_bp(0, 7_000, 4_000) == 0


def test_freeze_thaw_damage_counts_only_wet_cycles() -> None:
    assert freeze_thaw_damage_index(40, 10, 5_000) == 200
    assert freeze_thaw_damage_index(73, 5, 10_000) == 365
    assert freeze_thaw_damage_index(40, 10, 0) == 0


def test_crew_size_scales_with_depth_and_deadline() -> None:
    assert snow_removal_crew_size(1_000, 100, 250, 2) == 2
    assert snow_removal_crew_size(1_000, 200, 250, 2) == 4
    assert snow_removal_crew_size(900, 50, 200, 1) == 3
    assert snow_removal_crew_size(0, 100, 250, 2) == 0


def test_out_of_band_snow_readings_are_refused() -> None:
    refuses(lambda: snow_load_on_tilt_kg_per_m2(3_001, 300, 0))
    refuses(lambda: snow_load_on_tilt_kg_per_m2(200, 49, 0))
    refuses(lambda: snow_shedding_days(100, 91, 10))
    refuses(lambda: panel_snow_coverage_bp(40, 0, 101))
    refuses(lambda: freeze_thaw_damage_index(366, 1, 5_000))
    refuses(lambda: snow_fence_reduction_bp(3_001, 1, 5_000))
    refuses(lambda: snow_albedo_gain_bp(10_001, 7_000, 4_000))


def test_impossible_snow_inputs_are_refused() -> None:
    refuses(lambda: snow_shedding_days(100, 0, 0))
    refuses(lambda: snow_yield_loss_bp(101, 100, 8_000))
    refuses(lambda: snow_structural_margin_bp(0, 50))
    refuses(lambda: snow_clearing_net_benefit_cents(-1, 20, 600))
    refuses(lambda: snow_melt_water_litres(100, -10, 300))
    refuses(lambda: snow_removal_crew_size(1_000, 100, 0, 2))
    refuses(lambda: snow_removal_crew_size(1_000, 100, 250, 0))
