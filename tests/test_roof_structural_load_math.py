"""Exact-value and refusal tests for roof structural load arithmetic."""

from solarline.roof_structural_load_math import (
    additional_panels_by_reserve,
    array_dead_load_grams_per_m2,
    ballast_block_count,
    ballast_grams_per_m2,
    dead_load_share_bp,
    factored_load_grams_per_m2,
    max_feet_spacing_mm,
    point_load_grams,
    point_load_pressure_grams_per_m2,
    reserve_capacity_grams_per_m2,
    reserve_utilisation_bp,
    safety_margin_bp,
    total_ballast_grams,
    total_service_load_grams_per_m2,
)
from tests.conftest import refuses


def test_dead_and_service_loads_add_up() -> None:
    assert array_dead_load_grams_per_m2(12_000, 3_000, 500) == 15_500
    assert array_dead_load_grams_per_m2(0, 0, 0) == 0
    assert total_service_load_grams_per_m2(15_500, 10_000) == 25_500


def test_factored_load_applies_both_code_factors() -> None:
    assert factored_load_grams_per_m2(15_500, 10_000, 12_000, 16_000) == 34_600
    assert factored_load_grams_per_m2(9_999, 1, 15_000, 15_000) == 15_000
    assert factored_load_grams_per_m2(15_500, 10_000, 10_000, 10_000) == 25_500


def test_reserve_capacity_is_signed() -> None:
    assert reserve_capacity_grams_per_m2(50_000, 35_000) == 15_000
    assert reserve_capacity_grams_per_m2(30_000, 35_000) == -5_000
    assert reserve_capacity_grams_per_m2(35_000, 35_000) == 0


def test_reserve_utilisation_can_exceed_full() -> None:
    assert reserve_utilisation_bp(35_000, 50_000) == 7_000
    assert reserve_utilisation_bp(60_000, 50_000) == 12_000
    assert reserve_utilisation_bp(35_000, 0) is None


def test_safety_margin_truncates_toward_zero() -> None:
    assert safety_margin_bp(60_000, 50_000) == 2_000
    assert safety_margin_bp(45_000, 50_000) == -1_000
    assert safety_margin_bp(49_999, 50_000) == 0
    assert safety_margin_bp(60_000, 0) is None


def test_ballast_only_for_the_shortfall() -> None:
    assert ballast_grams_per_m2(20_000, 15_500) == 4_500
    assert ballast_grams_per_m2(10_000, 15_500) == 0
    assert total_ballast_grams(4_500, 200) == 900_000
    assert total_ballast_grams(4_500, 0) == 0


def test_ballast_blocks_round_up() -> None:
    assert ballast_block_count(900_000, 25_000) == 36
    assert ballast_block_count(900_001, 25_000) == 37
    assert ballast_block_count(0, 25_000) == 0


def test_point_load_per_foot_and_unknown() -> None:
    assert point_load_grams(900_000, 60) == 15_000
    assert point_load_grams(1_000, 3) == 333
    assert point_load_grams(900_000, 0) is None


def test_point_load_pressure_over_pad_area() -> None:
    assert point_load_pressure_grams_per_m2(15_000, 10_000) == 1_500_000
    assert point_load_pressure_grams_per_m2(1_000, 30_000) == 33_333
    assert point_load_pressure_grams_per_m2(15_000, 0) is None


def test_feet_spacing_splits_the_span() -> None:
    assert max_feet_spacing_mm(12_000, 6) == 2_000
    assert max_feet_spacing_mm(10_000, 3) == 3_333
    assert max_feet_spacing_mm(12_000, 0) is None


def test_additional_panels_limited_by_reserve() -> None:
    assert additional_panels_by_reserve(15_000, 200, 22_000) == 136
    assert additional_panels_by_reserve(100, 10, 22_000) == 0
    assert additional_panels_by_reserve(0, 200, 22_000) == 0


def test_dead_load_share_and_unknown() -> None:
    assert dead_load_share_bp(15_500, 25_500) == 6_078
    assert dead_load_share_bp(25_500, 25_500) == 10_000
    assert dead_load_share_bp(0, 0) is None


def test_negative_loads_are_refused() -> None:
    refuses(lambda: array_dead_load_grams_per_m2(-1, 0, 0))
    refuses(lambda: total_service_load_grams_per_m2(0, -1))
    refuses(lambda: reserve_capacity_grams_per_m2(-1, 0))
    refuses(lambda: total_ballast_grams(-1, 200))
    refuses(lambda: point_load_grams(900_000, -1))


def test_factors_and_contradictions_are_refused() -> None:
    refuses(lambda: factored_load_grams_per_m2(1, 1, 30_001, 10_000))
    refuses(lambda: factored_load_grams_per_m2(1, 1, 10_000, -1))
    refuses(lambda: dead_load_share_bp(25_501, 25_500))
    refuses(lambda: ballast_block_count(900_000, 0))
    refuses(lambda: additional_panels_by_reserve(15_000, 200, 0))
