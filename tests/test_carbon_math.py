"""Exact-value and refusal tests for carbon arithmetic."""

from solarline.carbon_math import (
    avoided_emissions_grams,
    carbon_intensity_grams_per_kwh,
    degradation_adjusted_avoided_grams,
    embodied_payback_days,
    embodied_per_watt_grams,
    grid_factor_after_decline_grams_per_kwh,
    marginal_abatement_cost_cents_per_tonne,
    net_avoided_grams,
    offset_cost_cents,
    offset_coverage_bp,
    renewable_share_bp,
    residual_emissions_grams,
    scope_reduction_bp,
    tree_sequestration_grams,
)
from tests.conftest import refuses


def test_avoided_and_net_emissions() -> None:
    assert avoided_emissions_grams(1_000_000, 400) == 400_000
    assert avoided_emissions_grams(999, 400) == 399
    assert avoided_emissions_grams(0, 400) == 0
    assert net_avoided_grams(400_000, 50_000) == 350_000
    assert net_avoided_grams(40_000, 50_000) == -10_000
    refuses(lambda: avoided_emissions_grams(-1, 400))
    refuses(lambda: net_avoided_grams(400_000, -1))


def test_embodied_payback_rounds_up() -> None:
    assert embodied_payback_days(365_000, 365_000) == 365
    assert embodied_payback_days(1_001, 365) == 1_001
    assert embodied_payback_days(500, 365_000) == 1
    assert embodied_payback_days(0, 0) == 0
    assert embodied_payback_days(1_000, 0) is None
    refuses(lambda: embodied_payback_days(-1, 365))
    refuses(lambda: embodied_payback_days(1_000, -1))


def test_carbon_intensity_and_embodied_per_watt() -> None:
    assert carbon_intensity_grams_per_kwh(50_000, 1_000_000) == 50
    assert carbon_intensity_grams_per_kwh(999, 3_000) == 333
    assert carbon_intensity_grams_per_kwh(0, 0) is None
    refuses(lambda: carbon_intensity_grams_per_kwh(1, 0))
    assert embodied_per_watt_grams(50_000, 10_000) == 5
    assert embodied_per_watt_grams(1_001, 1_000) == 2
    assert embodied_per_watt_grams(0, 0) is None
    refuses(lambda: embodied_per_watt_grams(1, 0))


def test_offset_cost_coverage_and_residual() -> None:
    assert offset_cost_cents(1_000_000, 3_000) == 3_000
    assert offset_cost_cents(1, 3_000) == 1
    assert offset_cost_cents(500_000, 3_001) == 1_501
    assert offset_cost_cents(0, 3_000) == 0
    assert offset_coverage_bp(1_200, 1_000) == 12_000
    assert offset_coverage_bp(500, 1_000) == 5_000
    assert offset_coverage_bp(0, 0) is None
    refuses(lambda: offset_coverage_bp(1, 0))
    assert residual_emissions_grams(1_000, 1_200) == -200
    assert residual_emissions_grams(1_000, 400) == 600
    refuses(lambda: offset_cost_cents(-1, 3_000))
    refuses(lambda: residual_emissions_grams(1_000, -1))


def test_degradation_adjusted_avoided_compounds_yearly() -> None:
    assert degradation_adjusted_avoided_grams(100_000, 1_000, 3) == 271_000
    assert degradation_adjusted_avoided_grams(999, 3_333, 2) == 1_665
    assert degradation_adjusted_avoided_grams(100_000, 1_000, 0) == 0
    assert degradation_adjusted_avoided_grams(100_000, 0, 3) == 300_000
    refuses(lambda: degradation_adjusted_avoided_grams(100_000, 10_001, 3))
    refuses(lambda: degradation_adjusted_avoided_grams(100_000, 1_000, 101))
    refuses(lambda: degradation_adjusted_avoided_grams(100_000, 1_000, -1))


def test_marginal_abatement_cost_is_signed() -> None:
    assert marginal_abatement_cost_cents_per_tonne(300_000, 1_000_000) == 300_000
    assert marginal_abatement_cost_cents_per_tonne(-150_001, 1_000_000) == -150_001
    assert marginal_abatement_cost_cents_per_tonne(1, 3) == 333_333
    assert marginal_abatement_cost_cents_per_tonne(100, 0) is None
    refuses(lambda: marginal_abatement_cost_cents_per_tonne(1_000_000_000_001, 100))
    refuses(lambda: marginal_abatement_cost_cents_per_tonne(100, -1))


def test_renewable_share_and_scope_reduction() -> None:
    assert renewable_share_bp(7_500, 10_000) == 7_500
    assert renewable_share_bp(0, 0) is None
    refuses(lambda: renewable_share_bp(10_001, 10_000))
    assert scope_reduction_bp(1_000, 700) == 3_000
    assert scope_reduction_bp(1_000, 1_200) == -2_000
    assert scope_reduction_bp(3, 4) == -3_334
    assert scope_reduction_bp(0, 0) is None
    refuses(lambda: scope_reduction_bp(0, 1))
    refuses(lambda: scope_reduction_bp(-1, 0))


def test_grid_factor_decline_and_tree_sequestration() -> None:
    assert grid_factor_after_decline_grams_per_kwh(400, 1_000, 2) == 324
    assert grid_factor_after_decline_grams_per_kwh(400, 1_000, 0) == 400
    assert grid_factor_after_decline_grams_per_kwh(999, 3_333, 1) == 666
    refuses(lambda: grid_factor_after_decline_grams_per_kwh(400, 1_000, 101))
    assert tree_sequestration_grams(100, 20_000, 10, 8_000) == 16_000_000
    assert tree_sequestration_grams(3, 999, 1, 3_333) == 998
    assert tree_sequestration_grams(0, 20_000, 10, 8_000) == 0
    refuses(lambda: tree_sequestration_grams(100, 20_000, 10, 10_001))
    refuses(lambda: tree_sequestration_grams(-1, 20_000, 10, 8_000))


def test_boundary_values_across_carbon() -> None:
    assert avoided_emissions_grams(1_000, 1) == 1
    assert net_avoided_grams(0, 0) == 0
    assert offset_coverage_bp(1, 3) == 3_333
    assert renewable_share_bp(1, 3) == 3_333
    refuses(lambda: embodied_per_watt_grams(-1, 100))
