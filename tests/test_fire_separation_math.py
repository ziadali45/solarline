"""Exact-value and refusal tests for fire separation arithmetic."""

from solarline.fire_separation_math import (
    access_pathway_area_m2,
    combustible_load_grams_per_m2,
    detector_count,
    detector_spacing_mm,
    egress_travel_margin_mm,
    fire_rating_gap_minutes,
    pathway_share_bp,
    pathway_width_margin_mm,
    rating_coverage_bp,
    separation_distance_mm,
    separation_zone_count,
    setback_area_loss_m2,
    total_heat_megajoules,
    usable_roof_area_m2,
    usable_share_bp,
)
from tests.conftest import refuses


def test_setback_strip_and_usable_area() -> None:
    assert setback_area_loss_m2(120, 1_500) == 180
    assert setback_area_loss_m2(101, 999) == 100
    assert usable_roof_area_m2(800, 180, 60) == 560
    assert usable_roof_area_m2(800, 800, 0) == 0


def test_usable_and_pathway_shares() -> None:
    assert usable_share_bp(560, 800) == 7_000
    assert usable_share_bp(0, 0) is None
    assert pathway_share_bp(60, 800) == 750
    assert pathway_share_bp(0, 0) is None


def test_access_pathway_footprint() -> None:
    assert access_pathway_area_m2(40_000, 1_500) == 60
    assert access_pathway_area_m2(33_333, 999) == 33
    assert access_pathway_area_m2(0, 1_500) == 0


def test_pathway_width_margin_is_signed() -> None:
    assert pathway_width_margin_mm(1_500, 1_200) == 300
    assert pathway_width_margin_mm(900, 1_200) == -300
    assert pathway_width_margin_mm(1_200, 1_200) == 0


def test_rating_gap_and_coverage() -> None:
    assert fire_rating_gap_minutes(90, 60) == 30
    assert fire_rating_gap_minutes(30, 60) == -30
    assert rating_coverage_bp(90, 60) == 15_000
    assert rating_coverage_bp(30, 60) == 5_000
    assert rating_coverage_bp(90, 0) is None


def test_detector_count_rounds_up() -> None:
    assert detector_count(800, 50) == 16
    assert detector_count(801, 50) == 17
    assert detector_count(0, 50) == 0


def test_detector_spacing_matches_coverage_cell() -> None:
    assert detector_spacing_mm(50) == 7_071
    assert detector_spacing_mm(100) == 10_000
    assert detector_spacing_mm(1) == 1_000


def test_separation_distance_from_rating() -> None:
    assert separation_distance_mm(60, 50) == 3_000
    assert separation_distance_mm(0, 50) == 0


def test_combustible_load_and_total_heat() -> None:
    assert combustible_load_grams_per_m2(400_000, 800) == 500
    assert combustible_load_grams_per_m2(999, 10) == 99
    assert combustible_load_grams_per_m2(400_000, 0) is None
    assert total_heat_megajoules(400, 20) == 8_000


def test_egress_travel_margin_is_signed() -> None:
    assert egress_travel_margin_mm(45_000, 38_000) == 7_000
    assert egress_travel_margin_mm(30_000, 38_000) == -8_000


def test_separation_zones_between_blocks() -> None:
    assert separation_zone_count(60_000, 15_000) == 3
    assert separation_zone_count(60_001, 15_000) == 4
    assert separation_zone_count(15_000, 15_000) == 0
    assert separation_zone_count(0, 15_000) == 0


def test_losses_beyond_the_roof_are_refused() -> None:
    refuses(lambda: usable_roof_area_m2(800, 700, 101))
    refuses(lambda: usable_share_bp(801, 800))
    refuses(lambda: pathway_share_bp(801, 800))


def test_negative_and_zero_coverage_inputs_are_refused() -> None:
    refuses(lambda: setback_area_loss_m2(-1, 1_500))
    refuses(lambda: detector_count(800, 0))
    refuses(lambda: detector_spacing_mm(0))
    refuses(lambda: separation_zone_count(60_000, 0))
    refuses(lambda: fire_rating_gap_minutes(-1, 60))
