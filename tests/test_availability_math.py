"""Exact-value and refusal tests for fleet availability arithmetic."""

import pytest

from solarline.availability_math import (
    alert_precision_bp,
    capacity_weighted_uptime_bp,
    contractual_availability_shortfall_bp,
    data_completeness_bp,
    downtime_budget_minutes,
    fault_response_compliance_bp,
    inverter_availability_excluding_grid_bp,
    liquidated_damages_cents,
    lost_yield_from_downtime_wh,
    mean_time_to_repair_minutes,
    monitoring_coverage_bp,
    repeat_fault_rate_bp,
)
from solarline.errors import InputError


def test_uptime_is_weighted_by_capacity_not_site_count() -> None:
    assert capacity_weighted_uptime_bp([(100, 10_000), (300, 9_000)]) == 9_250
    assert capacity_weighted_uptime_bp([(500, 8_000)]) == 8_000
    assert capacity_weighted_uptime_bp([(100, 0), (100, 10_000)]) == 5_000


def test_lost_yield_uses_available_sun_during_outage() -> None:
    assert lost_yield_from_downtime_wh(100_000, 120, 5_000) == 100_000
    assert lost_yield_from_downtime_wh(100_000, 120, 0) == 0
    assert lost_yield_from_downtime_wh(50_000, 60, 10_000) == 50_000


def test_response_compliance_unknown_without_faults() -> None:
    assert fault_response_compliance_bp(9, 10) == 9_000
    assert fault_response_compliance_bp(0, 0) is None
    assert fault_response_compliance_bp(10, 10) == 10_000


def test_mean_repair_time_rounds_up_and_handles_empty() -> None:
    assert mean_time_to_repair_minutes(100, 3) == 34
    assert mean_time_to_repair_minutes(90, 3) == 30
    assert mean_time_to_repair_minutes(0, 0) is None


def test_repeat_fault_rate_unknown_without_faults() -> None:
    assert repeat_fault_rate_bp(2, 20) == 1_000
    assert repeat_fault_rate_bp(0, 0) is None


def test_alert_precision_counts_only_true_alerts() -> None:
    assert alert_precision_bp(45, 50) == 9_000
    assert alert_precision_bp(0, 0) is None
    assert alert_precision_bp(0, 12) == 0


def test_monitoring_coverage_unknown_without_capacity() -> None:
    assert monitoring_coverage_bp(900, 1_000) == 9_000
    assert monitoring_coverage_bp(0, 0) is None


def test_data_completeness_against_expected_schedule() -> None:
    assert data_completeness_bp(95, 100) == 9_500
    assert data_completeness_bp(0, 0) is None
    assert data_completeness_bp(100, 100) == 10_000


def test_grid_outages_leave_inverter_denominator() -> None:
    assert inverter_availability_excluding_grid_bp(10_000, 190, 500) == 9_800
    assert inverter_availability_excluding_grid_bp(1_000, 0, 0) == 10_000
    assert inverter_availability_excluding_grid_bp(500, 0, 500) is None


def test_shortfall_is_zero_when_guarantee_is_beaten() -> None:
    assert contractual_availability_shortfall_bp(9_700, 9_900) == 200
    assert contractual_availability_shortfall_bp(9_950, 9_900) == 0
    assert contractual_availability_shortfall_bp(9_900, 9_900) == 0


def test_damages_stop_at_contractual_cap() -> None:
    assert liquidated_damages_cents(200, 50, 8_000) == 8_000
    assert liquidated_damages_cents(100, 50, 8_000) == 5_000
    assert liquidated_damages_cents(0, 50, 8_000) == 0


def test_downtime_budget_converts_guarantee_to_minutes() -> None:
    assert downtime_budget_minutes(43_200, 9_900) == 432
    assert downtime_budget_minutes(43_200, 10_000) == 0
    assert downtime_budget_minutes(1_440, 9_000) == 144


def test_empty_fleet_and_bad_site_rows_are_refused() -> None:
    with pytest.raises(InputError):
        capacity_weighted_uptime_bp([])
    with pytest.raises(InputError):
        capacity_weighted_uptime_bp([(0, 9_000)])
    with pytest.raises(InputError):
        capacity_weighted_uptime_bp([(100, 10_001)])


def test_negative_availability_inputs_are_refused() -> None:
    with pytest.raises(InputError):
        lost_yield_from_downtime_wh(100_000, -5, 5_000)
    with pytest.raises(InputError):
        fault_response_compliance_bp(-1, 10)
    with pytest.raises(InputError):
        liquidated_damages_cents(100, -50, 8_000)
    with pytest.raises(InputError):
        downtime_budget_minutes(0, 9_900)


def test_impossible_availability_counts_are_refused() -> None:
    with pytest.raises(InputError):
        alert_precision_bp(51, 50)
    with pytest.raises(InputError):
        mean_time_to_repair_minutes(30, 0)
    with pytest.raises(InputError):
        inverter_availability_excluding_grid_bp(1_000, 600, 500)
    with pytest.raises(InputError):
        contractual_availability_shortfall_bp(9_700, 10_001)
    with pytest.raises(InputError):
        lost_yield_from_downtime_wh(100_000, 60, 10_001)
