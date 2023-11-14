"""Exact-value and refusal tests for corrosion and coating arithmetic."""

from solarline.corrosion_math import (
    cathodic_protection_current_ma,
    coating_cost_cents_per_m2,
    coating_life_remaining_years,
    corrosion_allowance_consumed_bp,
    corrosion_inspection_interval_days,
    corrosion_rate_um_per_year,
    fastener_replacement_count,
    galvanic_risk_index,
    repaint_interval_years,
    rust_grade_after_years,
    salt_deposition_class,
    section_loss_bp,
)
from tests.conftest import refuses


def test_coating_life_goes_negative_once_overdue() -> None:
    assert coating_life_remaining_years(200, 50, 10) == 15
    assert coating_life_remaining_years(205, 50, 10) == 15
    assert coating_life_remaining_years(50, 50, 10) == 0
    assert coating_life_remaining_years(30, 50, 10) == -2


def test_corrosion_rate_averages_loss_between_surveys() -> None:
    assert corrosion_rate_um_per_year(6_000, 5_500, 10) == 50
    assert corrosion_rate_um_per_year(6_000, 5_990, 3) == 3
    assert corrosion_rate_um_per_year(6_000, 6_000, 10) == 0


def test_galvanic_risk_grows_with_gap_and_cathode_area() -> None:
    assert galvanic_risk_index(-800, -300, 10_000) == 50
    assert galvanic_risk_index(-800, -300, 20_000) == 100
    assert galvanic_risk_index(-1_000, 200, 5_000) == 60
    assert galvanic_risk_index(-300, -300, 10_000) == 0


def test_salt_classes_step_at_the_salinity_bands() -> None:
    assert salt_deposition_class(0) == 0
    assert salt_deposition_class(4) == 0
    assert salt_deposition_class(5) == 1
    assert salt_deposition_class(19) == 1
    assert salt_deposition_class(20) == 2
    assert salt_deposition_class(60) == 3
    assert salt_deposition_class(299) == 3
    assert salt_deposition_class(300) == 4


def test_repaint_interval_keeps_the_safety_share() -> None:
    assert repaint_interval_years(250, 50, 10, 0) == 20
    assert repaint_interval_years(250, 50, 10, 2_000) == 16
    assert repaint_interval_years(130, 50, 8, 5_000) == 5


def test_section_loss_shares_the_metal_already_gone() -> None:
    assert section_loss_bp(6_000, 4_500) == 2_500
    assert section_loss_bp(3_000, 0) == 10_000
    assert section_loss_bp(6_000, 6_000) == 0


def test_section_loss_is_unknown_without_a_section() -> None:
    assert section_loss_bp(0, 0) is None


def test_cathodic_current_follows_coating_breakdown() -> None:
    assert cathodic_protection_current_ma(100, 20, 2_500) == 500
    assert cathodic_protection_current_ma(50, 30, 10_000) == 1_500
    assert cathodic_protection_current_ma(100, 20, 0) == 0


def test_rust_grade_progresses_along_the_scale() -> None:
    assert rust_grade_after_years(1, 10, 2_000) == 3
    assert rust_grade_after_years(2, 25, 1_000) == 4
    assert rust_grade_after_years(0, 3, 1_000) == 0
    assert rust_grade_after_years(5, 0, 5_000) == 5


def test_fastener_failures_compound_on_survivors() -> None:
    assert fastener_replacement_count(1_000, 1_000, 1) == 100
    assert fastener_replacement_count(1_000, 1_000, 2) == 190
    assert fastener_replacement_count(500, 2_000, 3) == 244
    assert fastener_replacement_count(1_000, 0, 10) == 0


def test_allowance_consumed_shares_the_sacrificial_metal() -> None:
    assert corrosion_allowance_consumed_bp(500, 125) == 2_500
    assert corrosion_allowance_consumed_bp(500, 500) == 10_000


def test_allowance_is_unknown_when_none_was_designed() -> None:
    assert corrosion_allowance_consumed_bp(0, 0) is None


def test_inspection_interval_tightens_with_risk() -> None:
    assert corrosion_inspection_interval_days(0, 365) == 365
    assert corrosion_inspection_interval_days(100, 365) == 182
    assert corrosion_inspection_interval_days(300, 360) == 90
    assert corrosion_inspection_interval_days(900, 365) == 36


def test_coating_cost_rounds_material_up_per_coat() -> None:
    assert coating_cost_cents_per_m2(1_200, 80, 300, 2) == 600
    assert coating_cost_cents_per_m2(999, 70, 150, 3) == 579
    assert coating_cost_cents_per_m2(1_000, 100, 0, 1) == 100


def test_out_of_band_corrosion_readings_are_refused() -> None:
    refuses(lambda: coating_life_remaining_years(100_001, 50, 10))
    refuses(lambda: galvanic_risk_index(-2_001, -300, 10_000))
    refuses(lambda: galvanic_risk_index(-800, -300, 100_001))
    refuses(lambda: cathodic_protection_current_ma(100, 501, 2_500))
    refuses(lambda: rust_grade_after_years(6, 1, 1_000))
    refuses(lambda: fastener_replacement_count(1_000, 1_000, 51))
    refuses(lambda: coating_cost_cents_per_m2(1_200, 80, 300, 0))


def test_impossible_corrosion_inputs_are_refused() -> None:
    refuses(lambda: corrosion_rate_um_per_year(5_500, 6_000, 10))
    refuses(lambda: galvanic_risk_index(-300, -800, 10_000))
    refuses(lambda: repaint_interval_years(50, 50, 10, 0))
    refuses(lambda: section_loss_bp(4_500, 6_000))
    refuses(lambda: rust_grade_after_years(4, 10, 2_000))
    refuses(lambda: corrosion_allowance_consumed_bp(500, 501))
    refuses(lambda: salt_deposition_class(-1))
