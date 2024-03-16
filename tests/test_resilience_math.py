"""Exact-value and refusal tests for resilience arithmetic."""

from solarline.resilience_math import (
    autonomy_days,
    autonomy_shortfall_minutes,
    backup_duration_minutes,
    critical_load_w,
    expected_unserved_wh,
    fuel_required_ml,
    fuel_runtime_minutes,
    load_shed_wh,
    outage_coverage_bp,
    priority_load_w,
    recharge_needed_wh,
    required_backup_wh,
    resilience_score_bp,
    solar_extended_autonomy_minutes,
)
from tests.conftest import refuses


def test_critical_load_and_backup_duration() -> None:
    assert critical_load_w(10_000, 3_000) == 3_000
    assert critical_load_w(999, 3_333) == 332
    assert backup_duration_minutes(10_000, 2_000) == 300
    assert backup_duration_minutes(999, 1_000) == 59
    assert backup_duration_minutes(0, 1_000) == 0
    assert backup_duration_minutes(1_000, 0) is None
    refuses(lambda: critical_load_w(10_000, 10_001))
    refuses(lambda: backup_duration_minutes(-1, 1_000))


def test_required_backup_includes_reserve_and_rounds_up() -> None:
    assert required_backup_wh(2_000, 240, 2_500) == 10_000
    assert required_backup_wh(1_000, 61, 0) == 1_017
    assert required_backup_wh(0, 240, 2_500) == 0
    refuses(lambda: required_backup_wh(2_000, 240, 10_001))
    refuses(lambda: required_backup_wh(2_000, -1, 0))


def test_autonomy_shortfall_is_signed() -> None:
    assert autonomy_shortfall_minutes(240, 180) == 60
    assert autonomy_shortfall_minutes(240, 300) == -60
    assert autonomy_shortfall_minutes(240, 240) == 0
    refuses(lambda: autonomy_shortfall_minutes(-1, 180))
    refuses(lambda: autonomy_shortfall_minutes(240, -1))


def test_solar_extended_autonomy_uses_net_drain() -> None:
    assert solar_extended_autonomy_minutes(10_000, 2_000, 500) == 400
    assert solar_extended_autonomy_minutes(999, 1_000, 1) == 60
    assert solar_extended_autonomy_minutes(10_000, 2_000, 2_000) is None
    assert solar_extended_autonomy_minutes(10_000, 2_000, 2_500) is None
    refuses(lambda: solar_extended_autonomy_minutes(10_000, 2_000, -1))


def test_load_shed_and_priority_tiers() -> None:
    assert load_shed_wh(10_000, 5_000, 120) == 10_000
    assert load_shed_wh(999, 3_333, 60) == 332
    refuses(lambda: load_shed_wh(10_000, 10_001, 120))
    assert priority_load_w(1_000, 2_000, 4_000, 0) == 0
    assert priority_load_w(1_000, 2_000, 4_000, 1) == 1_000
    assert priority_load_w(1_000, 2_000, 4_000, 2) == 3_000
    assert priority_load_w(1_000, 2_000, 4_000, 3) == 7_000
    refuses(lambda: priority_load_w(1_000, 2_000, 4_000, 4))
    refuses(lambda: priority_load_w(1_000, 2_000, 4_000, -1))
    refuses(lambda: priority_load_w(-1, 2_000, 4_000, 1))


def test_fuel_required_and_runtime() -> None:
    assert fuel_required_ml(5_000, 300, 120) == 3_000
    assert fuel_required_ml(1_000, 333, 61) == 339
    assert fuel_required_ml(0, 300, 120) == 0
    refuses(lambda: fuel_required_ml(5_000, -1, 120))
    assert fuel_runtime_minutes(3_000, 5_000, 300) == 120
    assert fuel_runtime_minutes(1_000, 3_000, 333) == 60
    assert fuel_runtime_minutes(0, 0, 0) == 0
    assert fuel_runtime_minutes(100, 0, 300) is None
    assert fuel_runtime_minutes(100, 1_000, 0) is None
    refuses(lambda: fuel_runtime_minutes(-1, 5_000, 300))


def test_outage_coverage_and_expected_unserved() -> None:
    assert outage_coverage_bp(300, 240) == 12_500
    assert outage_coverage_bp(120, 240) == 5_000
    assert outage_coverage_bp(0, 0) is None
    refuses(lambda: outage_coverage_bp(1, 0))
    assert expected_unserved_wh(2_000, 120, 500) == 200
    assert expected_unserved_wh(999, 61, 3_333) == 338
    assert expected_unserved_wh(2_000, 120, 0) == 0
    refuses(lambda: expected_unserved_wh(2_000, 120, 10_001))


def test_resilience_score_weights_duration_and_cover() -> None:
    assert resilience_score_bp(240, 240, 10_000) == 10_000
    assert resilience_score_bp(120, 240, 5_000) == 5_000
    assert resilience_score_bp(480, 240, 0) == 7_000
    assert resilience_score_bp(0, 240, 10_000) == 3_000
    refuses(lambda: resilience_score_bp(240, 0, 10_000))
    refuses(lambda: resilience_score_bp(240, 240, 10_001))


def test_recharge_needed_and_autonomy_days() -> None:
    assert recharge_needed_wh(9_000, 9_000) == 10_000
    assert recharge_needed_wh(1_000, 3_333) == 3_001
    assert recharge_needed_wh(0, 0) == 0
    assert recharge_needed_wh(1_000, 0) is None
    refuses(lambda: recharge_needed_wh(-1, 9_000))
    assert autonomy_days(50_000, 10_000, 5_000) == 10
    assert autonomy_days(9_999, 10_000, 5_000) == 1
    assert autonomy_days(50_000, 10_000, 10_000) is None
    assert autonomy_days(50_000, 10_000, 12_000) is None
    assert autonomy_days(0, 10_000, 0) == 0
    refuses(lambda: autonomy_days(50_000, -1, 0))


def test_boundary_values_across_resilience() -> None:
    assert critical_load_w(1, 10_000) == 1
    assert backup_duration_minutes(60, 60) == 60
    assert outage_coverage_bp(1, 3) == 3_333
    assert load_shed_wh(0, 5_000, 60) == 0
    refuses(lambda: solar_extended_autonomy_minutes(-1, 2_000, 500))
