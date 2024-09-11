"""Exact-value and refusal tests for corrosion protection sizing."""

from solarline.corrosion_protection_math import (
    anode_life_years,
    anode_mass_grams,
    cathodic_current_milliamps,
    coating_cost_cents,
    coating_life_years,
    coating_mass_grams,
    corrosion_allowance_um,
    galvanising_mass_grams_per_m2,
    galvanising_thickness_um,
    protection_margin_bp,
    recoat_count_over_horizon,
    remaining_section_bp,
    remaining_thickness_um,
    replacement_horizon_years,
    section_loss_bp,
)
from tests.conftest import refuses


def test_coating_life_from_thickness_and_rate() -> None:
    assert coating_life_years(85, 2_000) == 42
    assert coating_life_years(999, 3_333) == 299
    assert coating_life_years(0, 2_000) == 0


def test_remaining_thickness_goes_negative_when_spent() -> None:
    assert remaining_thickness_um(85, 2_000, 25) == 35
    assert remaining_thickness_um(85, 2_000, 50) == -15
    assert remaining_thickness_um(85, 0, 25) == 85


def test_galvanising_mass_and_thickness_convert() -> None:
    assert galvanising_mass_grams_per_m2(85) == 606
    assert galvanising_mass_grams_per_m2(70) == 499
    assert galvanising_thickness_um(607) == 85
    assert galvanising_thickness_um(500) == 70


def test_coating_mass_and_cost_over_an_area() -> None:
    assert coating_mass_grams(200, 606) == 121_200
    assert coating_mass_grams(0, 606) == 0
    assert coating_cost_cents(200, 1_500) == 300_000


def test_cathodic_current_from_area_and_density() -> None:
    assert cathodic_current_milliamps(200, 20) == 4_000
    assert cathodic_current_milliamps(200, 0) == 0


def test_anode_mass_for_a_design_life() -> None:
    assert anode_mass_grams(4_000, 25, 800) == 1_095_000
    assert anode_mass_grams(999, 10, 333) == 262_800
    assert anode_mass_grams(0, 25, 800) == 0


def test_anode_life_from_installed_mass() -> None:
    assert anode_life_years(1_095_000, 4_000, 800) == 25
    assert anode_life_years(99_999, 333, 777) == 26
    assert anode_life_years(0, 4_000, 800) == 0


def test_replacement_horizon_is_the_sooner_system() -> None:
    assert replacement_horizon_years(42, 25) == 25
    assert replacement_horizon_years(25, 42) == 25
    assert replacement_horizon_years(25, 25) == 25


def test_corrosion_allowance_over_design_life() -> None:
    assert corrosion_allowance_um(2_000, 25) == 50
    assert corrosion_allowance_um(3_333, 10) == 33
    assert corrosion_allowance_um(2_000, 0) == 0


def test_section_loss_and_remaining_share() -> None:
    assert section_loss_bp(500, 6_000) == 833
    assert section_loss_bp(7_000, 6_000) == 11_666
    assert section_loss_bp(500, 0) is None
    assert remaining_section_bp(500, 6_000) == 9_166
    assert remaining_section_bp(7_000, 6_000) == -1_666
    assert remaining_section_bp(500, 0) is None


def test_recoats_after_the_first_application() -> None:
    assert recoat_count_over_horizon(50, 25) == 1
    assert recoat_count_over_horizon(51, 25) == 2
    assert recoat_count_over_horizon(25, 25) == 0
    assert recoat_count_over_horizon(0, 25) == 0


def test_protection_margin_truncates_toward_zero() -> None:
    assert protection_margin_bp(42, 25) == 6_800
    assert protection_margin_bp(20, 25) == -2_000
    assert protection_margin_bp(24_999, 25_000) == 0
    assert protection_margin_bp(42, 0) is None


def test_zero_rates_and_capacities_are_refused() -> None:
    refuses(lambda: coating_life_years(85, 0))
    refuses(lambda: anode_mass_grams(4_000, 25, 0))
    refuses(lambda: anode_life_years(1_000, 0, 800))
    refuses(lambda: anode_life_years(1_000, 4_000, 0))
    refuses(lambda: recoat_count_over_horizon(50, 0))


def test_negative_protection_inputs_are_refused() -> None:
    refuses(lambda: remaining_thickness_um(-1, 2_000, 25))
    refuses(lambda: galvanising_mass_grams_per_m2(-1))
    refuses(lambda: cathodic_current_milliamps(-1, 20))
    refuses(lambda: section_loss_bp(-1, 6_000))
    refuses(lambda: coating_cost_cents(200, -1))
