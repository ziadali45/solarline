"""Exact-value and refusal tests for seismic anchorage arithmetic."""

from solarline.seismic_anchorage_math import (
    anchor_margin_bp,
    anchor_shear_newtons,
    anchor_tension_newtons,
    anchors_required,
    combined_anchor_utilisation_bp,
    component_force_newtons,
    design_base_shear_newtons,
    drift_limit_margin_mm,
    drift_mm,
    ductility_reduced_demand_newtons,
    period_estimate_ms,
    redundancy_share_bp,
    residual_capacity_newtons,
    spectral_base_shear_newtons,
)
from tests.conftest import refuses


def test_spectral_and_design_base_shear() -> None:
    assert spectral_base_shear_newtons(500_000, 4_000) == 200_000
    assert spectral_base_shear_newtons(999, 3_333) == 332
    assert design_base_shear_newtons(500_000, 4_000, 12_500) == 250_000


def test_ductility_divides_elastic_demand() -> None:
    assert ductility_reduced_demand_newtons(250_000, 40_000) == 62_500
    assert ductility_reduced_demand_newtons(99_999, 30_000) == 33_333
    assert ductility_reduced_demand_newtons(250_000, 10_000) == 250_000


def test_anchor_shear_and_tension_sharing() -> None:
    assert anchor_shear_newtons(62_500, 25) == 2_500
    assert anchor_shear_newtons(1_000, 3) == 333
    assert anchor_shear_newtons(62_500, 0) is None
    assert anchor_tension_newtons(90_000_000, 3_000, 10) == 3_000
    assert anchor_tension_newtons(1_000_000, 3_000, 3) == 111
    assert anchor_tension_newtons(90_000_000, 3_000, 0) is None


def test_combined_interaction_adds_both_shares() -> None:
    assert combined_anchor_utilisation_bp(2_500, 5_000, 3_000, 6_000) == 10_000
    assert combined_anchor_utilisation_bp(6_000, 5_000, 0, 6_000) == 12_000
    assert combined_anchor_utilisation_bp(0, 5_000, 0, 6_000) == 0


def test_anchor_margin_truncates_toward_zero() -> None:
    assert anchor_margin_bp(5_000, 2_500) == 10_000
    assert anchor_margin_bp(4_000, 5_000) == -2_000
    assert anchor_margin_bp(4_999, 5_000) == -2
    assert anchor_margin_bp(5_000, 0) is None


def test_anchors_required_rounds_up() -> None:
    assert anchors_required(62_500, 5_000) == 13
    assert anchors_required(60_000, 5_000) == 12
    assert anchors_required(0, 5_000) == 0


def test_redundancy_share_and_residual_capacity() -> None:
    assert redundancy_share_bp(2, 25) == 800
    assert redundancy_share_bp(0, 0) is None
    assert residual_capacity_newtons(5_000, 25, 2) == 115_000
    assert residual_capacity_newtons(5_000, 25, 25) == 0


def test_component_force_scales_with_height() -> None:
    assert component_force_newtons(500_000, 6_000, 12_000) == 250_000
    assert component_force_newtons(999, 1, 3) == 333
    assert component_force_newtons(500_000, 0, 0) is None


def test_drift_and_its_limit_margin() -> None:
    assert drift_mm(3_600, 200) == 72
    assert drift_mm(3_333, 333) == 110
    assert drift_limit_margin_mm(72, 72) == 0
    assert drift_limit_margin_mm(50, 72) == -22


def test_period_estimate_from_height() -> None:
    assert period_estimate_ms(12_000) == 1_200
    assert period_estimate_ms(9_999) == 999
    assert period_estimate_ms(0) == 0


def test_factors_outside_their_bands_are_refused() -> None:
    refuses(lambda: spectral_base_shear_newtons(1, 30_001))
    refuses(lambda: design_base_shear_newtons(1, 4_000, 20_001))
    refuses(lambda: ductility_reduced_demand_newtons(1, 9_999))
    refuses(lambda: ductility_reduced_demand_newtons(1, 80_001))
    refuses(lambda: drift_mm(3_600, 5_001))
    refuses(lambda: period_estimate_ms(300_001))


def test_contradictory_anchor_counts_are_refused() -> None:
    refuses(lambda: redundancy_share_bp(26, 25))
    refuses(lambda: residual_capacity_newtons(5_000, 25, 26))
    refuses(lambda: component_force_newtons(1, 12_001, 12_000))
    refuses(lambda: anchor_tension_newtons(1, 0, 10))
    refuses(lambda: combined_anchor_utilisation_bp(1, 0, 1, 6_000))
    refuses(lambda: anchors_required(62_500, 0))
