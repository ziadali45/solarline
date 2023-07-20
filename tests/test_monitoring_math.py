"""Exact-value tests for monitoring telemetry arithmetic."""

import pytest

from solarline.errors import InputError
from solarline.monitoring_math import (
    aggregated_interval_energy_wh,
    alarm_threshold_hysteresis,
    clock_skew_is_adequate,
    communications_uptime_bp,
    data_logger_buffer_days,
    heartbeat_missed_count,
    meter_accuracy_error_wh,
    outlier_deviation_bp,
    sample_completeness_bp,
    sensor_drift_bp,
    stale_reading_age_minutes,
    telemetry_gap_minutes,
)


def test_telemetry_gap_minutes() -> None:
    assert telemetry_gap_minutes(15, 3) == 45
    assert telemetry_gap_minutes(15, 0) == 0
    with pytest.raises(InputError):
        telemetry_gap_minutes(0, 3)
    with pytest.raises(InputError):
        telemetry_gap_minutes(15, -1)


def test_sample_completeness_bp() -> None:
    assert sample_completeness_bp(90, 96) == 9375
    assert sample_completeness_bp(96, 96) == 10_000
    assert sample_completeness_bp(0, 0) is None
    with pytest.raises(InputError):
        sample_completeness_bp(97, 96)
    with pytest.raises(InputError):
        sample_completeness_bp(-1, 96)


def test_sensor_drift_bp() -> None:
    assert sensor_drift_bp(1050, 1000) == 500
    assert sensor_drift_bp(950, 1000) == -500
    assert sensor_drift_bp(1000, 1000) == 0
    assert sensor_drift_bp(2, 3) == -3333
    assert sensor_drift_bp(5, 0) is None
    with pytest.raises(InputError):
        sensor_drift_bp(-1, 1000)


def test_alarm_threshold_hysteresis() -> None:
    assert alarm_threshold_hysteresis(1000, 500) == 950
    assert alarm_threshold_hysteresis(1000, 0) == 1000
    assert alarm_threshold_hysteresis(1000, 10_000) == 0
    with pytest.raises(InputError):
        alarm_threshold_hysteresis(1000, 10_001)
    with pytest.raises(InputError):
        alarm_threshold_hysteresis(-1, 500)


def test_data_logger_buffer_days() -> None:
    assert data_logger_buffer_days(10_000, 96) == 104
    assert data_logger_buffer_days(95, 96) == 0
    assert data_logger_buffer_days(100, 0) is None
    with pytest.raises(InputError):
        data_logger_buffer_days(-1, 96)
    with pytest.raises(InputError):
        data_logger_buffer_days(100, -96)


def test_communications_uptime_bp() -> None:
    assert communications_uptime_bp(1410, 1440) == 9791
    assert communications_uptime_bp(0, 1440) == 0
    assert communications_uptime_bp(0, 0) is None
    with pytest.raises(InputError):
        communications_uptime_bp(1441, 1440)


def test_stale_reading_age_minutes() -> None:
    assert stale_reading_age_minutes(10_000, 9400) == 600
    assert stale_reading_age_minutes(10_000, 10_000) == 0
    with pytest.raises(InputError):
        stale_reading_age_minutes(10_000, 10_001)
    with pytest.raises(InputError):
        stale_reading_age_minutes(-1, 0)


def test_outlier_deviation_bp() -> None:
    assert outlier_deviation_bp(1200, 1000) == 2000
    assert outlier_deviation_bp(800, 1000) == 2000
    assert outlier_deviation_bp(1000, 1000) == 0
    assert outlier_deviation_bp(5, 0) is None
    with pytest.raises(InputError):
        outlier_deviation_bp(5, -1)


def test_aggregated_interval_energy_wh() -> None:
    assert aggregated_interval_energy_wh([(600, 30), (300, 20)]) == 400
    assert aggregated_interval_energy_wh([(100, 1), (100, 1), (100, 1)]) == 5
    assert aggregated_interval_energy_wh([(0, 60)]) == 0
    with pytest.raises(InputError):
        aggregated_interval_energy_wh([])
    with pytest.raises(InputError):
        aggregated_interval_energy_wh([(-100, 30)])
    with pytest.raises(InputError):
        aggregated_interval_energy_wh([(100, -30)])


def test_meter_accuracy_error_wh() -> None:
    assert meter_accuracy_error_wh(1050, 1000) == 50
    assert meter_accuracy_error_wh(950, 1000) == -50
    assert meter_accuracy_error_wh(1000, 1000) == 0
    with pytest.raises(InputError):
        meter_accuracy_error_wh(-1, 1000)


def test_clock_skew_is_adequate() -> None:
    assert clock_skew_is_adequate(1030, 1000, 30) is True
    assert clock_skew_is_adequate(970, 1000, 30) is True
    assert clock_skew_is_adequate(1031, 1000, 30) is False
    with pytest.raises(InputError):
        clock_skew_is_adequate(1000, 1000, -1)


def test_heartbeat_missed_count() -> None:
    assert heartbeat_missed_count(3600, 900) == 4
    assert heartbeat_missed_count(3599, 900) == 3
    assert heartbeat_missed_count(0, 900) == 0
    with pytest.raises(InputError):
        heartbeat_missed_count(3600, 0)
    with pytest.raises(InputError):
        heartbeat_missed_count(-1, 900)
