"""Exact-value and refusal tests for inspection and yield arithmetic."""

from solarline.quality_inspection_math import (
    defect_rate_bp,
    defects_per_thousand_units,
    escape_rate_bp,
    expected_escapes,
    first_pass_yield_bp,
    inspection_cost_per_unit_cents,
    inspection_minutes_for_batch,
    rework_cost_cents,
    rework_share_bp,
    sample_size_for_batch,
    sampling_share_bp,
    scrap_value_cents,
    weighted_quality_score_bp,
    yield_gap_bp,
)
from tests.conftest import refuses


def test_defect_rate_and_first_pass_yield() -> None:
    assert defect_rate_bp(25, 1_000) == 250
    assert first_pass_yield_bp(940, 1_000) == 9_400
    assert defect_rate_bp(0, 0) is None
    assert first_pass_yield_bp(0, 0) is None


def test_sampling_and_rework_shares() -> None:
    assert sampling_share_bp(50, 1_000) == 500
    assert rework_share_bp(40, 1_000) == 400
    assert sampling_share_bp(0, 0) is None
    assert rework_share_bp(0, 0) is None


def test_rework_cost_at_the_hourly_rate() -> None:
    assert rework_cost_cents(90, 4_000) == 6_000
    assert rework_cost_cents(1, 1_000) == 16
    assert rework_cost_cents(0, 4_000) == 0


def test_escape_rate_and_defect_density() -> None:
    assert escape_rate_bp(5, 50) == 1_000
    assert escape_rate_bp(0, 0) is None
    assert defects_per_thousand_units(30, 1_000) == 30
    assert defects_per_thousand_units(2_500, 1_000) == 2_500
    assert defects_per_thousand_units(30, 0) is None


def test_inspection_cost_per_unit() -> None:
    assert inspection_cost_per_unit_cents(20_000, 1_000) == 20
    assert inspection_cost_per_unit_cents(999, 10) == 99
    assert inspection_cost_per_unit_cents(20_000, 0) is None


def test_sample_size_rounds_up_never_under() -> None:
    assert sample_size_for_batch(1_000, 500) == 50
    assert sample_size_for_batch(333, 1_000) == 34
    assert sample_size_for_batch(0, 500) == 0


def test_yield_gap_and_scrap_value() -> None:
    assert yield_gap_bp(9_400, 9_500) == -100
    assert yield_gap_bp(9_600, 9_500) == 100
    assert scrap_value_cents(10, 2_500) == 25_000
    assert scrap_value_cents(0, 2_500) == 0


def test_weighted_quality_score_inverts_leaks() -> None:
    assert weighted_quality_score_bp(9_000, 1_000, 2_000) == 8_800
    assert weighted_quality_score_bp(10_000, 0, 0) == 10_000
    assert weighted_quality_score_bp(0, 10_000, 10_000) == 0


def test_expected_escapes_after_detection() -> None:
    assert expected_escapes(10_000, 500, 9_000) == 50
    assert expected_escapes(10_000, 500, 10_000) == 0
    assert expected_escapes(10_000, 0, 0) == 0


def test_inspection_minutes_from_milli_minutes() -> None:
    assert inspection_minutes_for_batch(1_000, 2_500) == 2_500
    assert inspection_minutes_for_batch(3, 333) == 0


def test_shares_contradicting_totals_are_refused() -> None:
    refuses(lambda: defect_rate_bp(1_001, 1_000))
    refuses(lambda: first_pass_yield_bp(1_001, 1_000))
    refuses(lambda: sampling_share_bp(1_001, 1_000))
    refuses(lambda: escape_rate_bp(51, 50))
    refuses(lambda: rework_share_bp(1_001, 1_000))


def test_negative_and_out_of_band_inputs_are_refused() -> None:
    refuses(lambda: rework_cost_cents(-1, 4_000))
    refuses(lambda: defects_per_thousand_units(-1, 1_000))
    refuses(lambda: inspection_cost_per_unit_cents(-1, 1_000))
    refuses(lambda: sample_size_for_batch(1_000, 0))
    refuses(lambda: sample_size_for_batch(1_000, 10_001))
    refuses(lambda: yield_gap_bp(10_001, 9_500))
    refuses(lambda: scrap_value_cents(-1, 2_500))
    refuses(lambda: weighted_quality_score_bp(9_000, -1, 0))
    refuses(lambda: expected_escapes(1_000, 10_001, 9_000))
    refuses(lambda: inspection_minutes_for_batch(-1, 2_500))
