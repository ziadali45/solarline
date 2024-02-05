"""Exact-value, boundary and refusal tests for monitoring arithmetic."""

import pytest

from solarline.errors import InputError
from solarline.monitoring_math import (
    alert_state,
    data_completeness_bp,
    drift_corrected_watts,
    sensor_drift_bp,
    telemetry_energy_gap_wh,
    telemetry_gap_minutes,
)


def test_gap_minutes_from_missing_readings() -> None:
    # A day at 15-minute intervals offers 96 slots; 84 arrived.
    assert telemetry_gap_minutes(1_440, 15, 84) == 180
    assert telemetry_gap_minutes(1_440, 15, 96) == 0
    assert telemetry_gap_minutes(1_440, 15, 0) == 1_440
    assert telemetry_gap_minutes(60, 5, 11) == 5


def test_gap_minutes_refuses_inconsistent_schedule() -> None:
    with pytest.raises(InputError):
        telemetry_gap_minutes(1_440, 7, 100)
    with pytest.raises(InputError):
        telemetry_gap_minutes(1_440, 15, 97)
    with pytest.raises(InputError) as caught:
        telemetry_gap_minutes(1_440, 15, -1)
    assert caught.value.code == "negative_readings_received"
    with pytest.raises(InputError):
        telemetry_gap_minutes(0, 15, 0)
    with pytest.raises(InputError):
        telemetry_gap_minutes(1_440, 0, 0)


def test_energy_gap_prices_the_silence() -> None:
    # Twelve missing quarter-hours at 5 kW average.
    assert telemetry_energy_gap_wh(12, 15, 5_000) == 15_000
    assert telemetry_energy_gap_wh(0, 15, 5_000) == 0
    assert telemetry_energy_gap_wh(4, 15, 0) == 0
    # 7 minutes at 100 W is 11.66... Wh, rounded up to 12.
    assert telemetry_energy_gap_wh(1, 7, 100) == 12
    assert telemetry_energy_gap_wh(1, 60, 1_000) == 1_000


def test_energy_gap_refusals() -> None:
    with pytest.raises(InputError) as caught:
        telemetry_energy_gap_wh(-1, 15, 5_000)
    assert caught.value.code == "negative_missing_readings"
    with pytest.raises(InputError):
        telemetry_energy_gap_wh(12, 0, 5_000)
    with pytest.raises(InputError):
        telemetry_energy_gap_wh(12, 15, -5_000)


def test_completeness_share_of_expected() -> None:
    assert data_completeness_bp(84, 96) == 8_750
    assert data_completeness_bp(96, 96) == 10_000
    assert data_completeness_bp(0, 96) == 0
    assert data_completeness_bp(0, 0) is None
    assert data_completeness_bp(1, 3) == 3_333
    assert data_completeness_bp(2, 3) == 6_666


def test_completeness_refusals() -> None:
    with pytest.raises(InputError):
        data_completeness_bp(97, 96)
    with pytest.raises(InputError) as caught:
        data_completeness_bp(-1, 96)
    assert caught.value.code == "negative_readings_received"


def test_sensor_drift_keeps_its_sign() -> None:
    assert sensor_drift_bp(1_050, 1_000) == 500
    assert sensor_drift_bp(990, 1_000) == -100
    assert sensor_drift_bp(1_000, 1_000) == 0
    # -2/3 of the reference is -6666.66... bp, floored to -6667.
    assert sensor_drift_bp(1, 3) == -6_667
    assert sensor_drift_bp(4, 3) == 3_333


def test_sensor_drift_refusals() -> None:
    with pytest.raises(InputError):
        sensor_drift_bp(1_000, 0)
    with pytest.raises(InputError) as caught:
        sensor_drift_bp(-1, 1_000)
    assert caught.value.code == "negative_measured_watts"


def test_drift_correction_recovers_true_value() -> None:
    assert drift_corrected_watts(1_050, 500) == 1_000
    assert drift_corrected_watts(990, -100) == 1_000
    assert drift_corrected_watts(1_000, 0) == 1_000
    assert drift_corrected_watts(0, 500) == 0
    assert drift_corrected_watts(11_000, 90_000) == 1_100
    assert drift_corrected_watts(100, -9_000) == 1_000


def test_drift_correction_refusals() -> None:
    with pytest.raises(InputError):
        drift_corrected_watts(1_000, -10_000)
    with pytest.raises(InputError):
        drift_corrected_watts(1_000, 90_001)
    with pytest.raises(InputError):
        drift_corrected_watts(-1_000, 500)


def test_alert_activates_at_trigger() -> None:
    # Trigger 10 kW, 10% hysteresis: clear level is 9 kW.
    assert alert_state(10_000, 10_000, 1_000, 0) == 1
    assert alert_state(12_000, 10_000, 1_000, 0) == 1
    assert alert_state(9_500, 10_000, 1_000, 1) == 1
    assert alert_state(9_500, 10_000, 1_000, 0) == 0


def test_alert_releases_at_clear_level() -> None:
    assert alert_state(9_000, 10_000, 1_000, 1) == 0
    assert alert_state(8_999, 10_000, 1_000, 1) == 0
    assert alert_state(0, 10_000, 1_000, 1) == 0
    assert alert_state(10_000, 10_000, 0, 0) == 1
    assert alert_state(9_999, 10_000, 0, 1) == 0


def test_alert_refusals() -> None:
    with pytest.raises(InputError):
        alert_state(10_000, 10_000, 10_001, 0)
    with pytest.raises(InputError):
        alert_state(10_000, 10_000, 1_000, 2)
    with pytest.raises(InputError) as caught:
        alert_state(-1, 10_000, 1_000, 0)
    assert caught.value.code == "negative_value_watts"
