"""Exact-value and refusal tests for material recovery arithmetic."""

from __future__ import annotations

from solarline.material_recovery_math import (
    avoided_landfill_cost_cents,
    break_even_price_cents_per_kg,
    mass_per_panel_grams,
    material_value_cents,
    net_recovery_value_cents,
    processing_cost_cents,
    processing_margin_bp,
    purity_adjusted_value_cents,
    recovered_material_grams,
    recovery_rate_bp,
    residue_disposal_cost_cents,
    residue_grams,
    silver_yield_grams,
    transport_cost_cents,
    value_per_panel_cents,
)
from tests.conftest import refuses


def test_recovered_mass_and_residue() -> None:
    assert recovered_material_grams(20_000, 9_500) == 19_000
    assert recovered_material_grams(3, 3_333) == 0
    assert recovered_material_grams(20_000, 10_000) == 20_000
    assert residue_grams(20_000, 19_000) == 1_000
    assert residue_grams(20_000, 20_000) == 0
    assert recovery_rate_bp(19_000, 20_000) == 9_500
    assert recovery_rate_bp(0, 0) is None
    refuses(lambda: recovered_material_grams(20_000, 10_001))
    refuses(lambda: residue_grams(20_000, 20_001))
    refuses(lambda: recovery_rate_bp(20_001, 20_000))


def test_value_floors_and_processing_cost_rounds_up() -> None:
    assert material_value_cents(19_000, 250) == 4_750
    assert material_value_cents(1_500, 333) == 499
    assert processing_cost_cents(20_000, 180) == 3_600
    assert processing_cost_cents(1_500, 333) == 500
    assert processing_cost_cents(0, 180) == 0
    refuses(lambda: material_value_cents(-1, 250))
    refuses(lambda: processing_cost_cents(20_000, -1))


def test_net_value_is_signed() -> None:
    assert net_recovery_value_cents(4_750, 3_600, 500) == 650
    assert net_recovery_value_cents(1_000, 3_600, 500) == -3_100
    assert processing_margin_bp(5_000, 4_000) == 2_000
    assert processing_margin_bp(5_000, 6_000) == -2_000
    assert processing_margin_bp(3, 2) == 3_333
    assert processing_margin_bp(3, 4) == -3_333
    assert processing_margin_bp(0, 4_000) is None
    refuses(lambda: net_recovery_value_cents(4_750, -1, 500))
    refuses(lambda: processing_margin_bp(-1, 4_000))


def test_per_panel_figures_and_empty_batch() -> None:
    assert value_per_panel_cents(475_000, 100) == 4_750
    assert value_per_panel_cents(100, 3) == 33
    assert value_per_panel_cents(0, 0) is None
    assert mass_per_panel_grams(2_000_000, 100) == 20_000
    assert mass_per_panel_grams(0, 0) is None
    refuses(lambda: value_per_panel_cents(100, 0))
    refuses(lambda: mass_per_panel_grams(100, 0))
    refuses(lambda: value_per_panel_cents(475_000, -1))


def test_break_even_and_avoided_landfill() -> None:
    assert break_even_price_cents_per_kg(4_100, 19_000) == 216
    assert break_even_price_cents_per_kg(3_800, 19_000) == 200
    assert break_even_price_cents_per_kg(4_100, 0) is None
    assert avoided_landfill_cost_cents(19_000, 120) == 2_280
    assert avoided_landfill_cost_cents(1_500, 333) == 499
    refuses(lambda: break_even_price_cents_per_kg(-1, 19_000))
    refuses(lambda: avoided_landfill_cost_cents(19_000, -1))


def test_purity_silver_and_transport() -> None:
    assert purity_adjusted_value_cents(4_750, 9_000) == 4_275
    assert purity_adjusted_value_cents(4_750, 0) == 0
    assert silver_yield_grams(100, 20, 9_000) == 1_800
    assert silver_yield_grams(3, 1, 3_333) == 0
    assert transport_cost_cents(2_000_000, 50, 2) == 200_000
    assert transport_cost_cents(1_500, 10, 3) == 45
    assert transport_cost_cents(1_500, 1, 1) == 2
    refuses(lambda: purity_adjusted_value_cents(4_750, 10_001))
    refuses(lambda: silver_yield_grams(-1, 20, 9_000))
    refuses(lambda: transport_cost_cents(1_500, -1, 3))


def test_residue_disposal_rounds_up() -> None:
    assert residue_disposal_cost_cents(1_000, 120) == 120
    assert residue_disposal_cost_cents(1_500, 333) == 500
    assert residue_disposal_cost_cents(0, 120) == 0
    refuses(lambda: residue_disposal_cost_cents(-1, 120))


def test_zero_inputs_are_exact_not_refused() -> None:
    assert recovered_material_grams(0, 9_500) == 0
    assert residue_grams(0, 0) == 0
    assert material_value_cents(0, 250) == 0
    assert net_recovery_value_cents(0, 0, 0) == 0
    assert break_even_price_cents_per_kg(0, 19_000) == 0
    assert avoided_landfill_cost_cents(0, 120) == 0
    assert purity_adjusted_value_cents(0, 9_000) == 0
    assert silver_yield_grams(0, 20, 9_000) == 0
    assert transport_cost_cents(0, 50, 2) == 0
