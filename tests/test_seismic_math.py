"""Exact-value and refusal tests for seismic load and anchoring arithmetic."""

from solarline.seismic_math import (
    anchor_pullout_margin_n,
    cable_slack_for_movement_mm,
    combined_wind_seismic_load_n,
    ductility_factor_bp,
    foundation_embedment_mm,
    inspection_priority_score_bp,
    seismic_gap_width_mm,
    seismic_insurance_deductible_cents,
    seismic_load_on_racking_n,
    soil_liquefaction_index_bp,
    spectral_acceleration_demand_bp,
    tilt_frame_overturning_margin_nm,
)
from tests.conftest import refuses


def test_racking_load_is_mass_times_spectral_acceleration() -> None:
    assert seismic_load_on_racking_n(1_000, 3_000) == 2_943
    assert seismic_load_on_racking_n(2_000, 5_000) == 9_810
    assert seismic_load_on_racking_n(500, 0) == 0


def test_anchor_margin_signs_when_demand_beats_capacity() -> None:
    assert anchor_pullout_margin_n(8_000, 5_000) == 3_000
    assert anchor_pullout_margin_n(5_000, 5_000) == 0
    assert anchor_pullout_margin_n(4_000, 6_500) == -2_500


def test_overturning_margin_balances_weight_against_inertia() -> None:
    assert tilt_frame_overturning_margin_nm(1_000, 2_000, 1_000, 3_000) == 6_867
    assert tilt_frame_overturning_margin_nm(1_000, 2_000, 1_000, 0) == 9_810


def test_narrow_tall_frame_under_strong_shaking_overturns() -> None:
    assert tilt_frame_overturning_margin_nm(1_000, 1_000, 2_000, 5_000) == -4_905


def test_liquefaction_needs_soil_water_and_shaking_together() -> None:
    assert soil_liquefaction_index_bp(8_000, 5_000, 6_000) == 2_400
    assert soil_liquefaction_index_bp(0, 5_000, 6_000) == 0
    assert soil_liquefaction_index_bp(10_000, 10_000, 10_000) == 10_000


def test_gap_absorbs_drift_from_both_neighbours() -> None:
    assert seismic_gap_width_mm(10_000, 200) == 400
    assert seismic_gap_width_mm(5_000, 100) == 100
    assert seismic_gap_width_mm(10_000, 0) == 0


def test_combined_load_is_root_sum_of_squares_not_a_sum() -> None:
    assert combined_wind_seismic_load_n(3_000, 4_000) == 5_000
    assert combined_wind_seismic_load_n(0, 5_000) == 5_000
    assert combined_wind_seismic_load_n(0, 0) == 0


def test_embedment_rounds_up_to_whole_millimetres() -> None:
    assert foundation_embedment_mm(50_000, 25_000) == 2_000
    assert foundation_embedment_mm(51_000, 25_000) == 2_040
    assert foundation_embedment_mm(1, 3_000) == 1


def test_site_amplification_scales_the_ground_motion() -> None:
    assert spectral_acceleration_demand_bp(3_000, 2_000) == 3_600
    assert spectral_acceleration_demand_bp(4_000, 0) == 4_000
    assert spectral_acceleration_demand_bp(0, 5_000) == 0


def test_ductility_is_ultimate_over_yield_travel() -> None:
    assert ductility_factor_bp(80, 20) == 40_000
    assert ductility_factor_bp(20, 20) == 10_000


def test_unmeasured_yield_point_leaves_ductility_unknown() -> None:
    assert ductility_factor_bp(50, 0) is None
    assert ductility_factor_bp(0, 0) is None


def test_priority_weights_damage_by_equipment_criticality() -> None:
    assert inspection_priority_score_bp(6_000, 8_000) == 4_800
    assert inspection_priority_score_bp(10_000, 1_000) == 1_000
    assert inspection_priority_score_bp(0, 10_000) == 0


def test_cable_slack_covers_movement_at_both_ends() -> None:
    assert cable_slack_for_movement_mm(10_000, 200) == 400
    assert cable_slack_for_movement_mm(2_500, 400) == 200


def test_deductible_is_percentage_subject_to_the_floor() -> None:
    assert seismic_insurance_deductible_cents(20_000_000, 500, 500_000) == 1_000_000
    assert seismic_insurance_deductible_cents(2_000_000, 500, 500_000) == 500_000


def test_accelerations_beyond_the_model_span_refuse() -> None:
    refuses(lambda: seismic_load_on_racking_n(1_000, 30_001))
    refuses(lambda: spectral_acceleration_demand_bp(3_000, 10_001))
    refuses(lambda: tilt_frame_overturning_margin_nm(1_000, 0, 1_000, 3_000))


def test_zero_loads_and_spans_stay_zero() -> None:
    assert seismic_gap_width_mm(0, 500) == 0
    assert cable_slack_for_movement_mm(0, 500) == 0
    assert foundation_embedment_mm(0, 25_000) == 0


def test_contradictions_and_missing_capacity_refuse() -> None:
    refuses(lambda: ductility_factor_bp(10, 20))
    refuses(lambda: foundation_embedment_mm(50_000, 0))
    refuses(lambda: soil_liquefaction_index_bp(8_000, -1, 6_000))
    refuses(lambda: combined_wind_seismic_load_n(-3_000, 4_000))
