"""Telemetry operations workflow gates assert outcomes."""

from solarline import services_telemetryops
from solarline.engine import Engine
from tests.conftest import (
    assert_refusal,
    make_alarm_threshold,
    make_data_logger,
    make_scada_point,
    make_telemetry_gap,
)


def test_activate_data_logger_gate(seeded_engine: Engine) -> None:
    make_data_logger(seeded_engine, "r8telemetryops1bad", channels_used="40")
    with assert_refusal("logger_channels_over"):
        services_telemetryops.activate_data_logger(seeded_engine, "r8telemetryops1bad", "boss")
    make_data_logger(seeded_engine, "r8telemetryops1", serial="LOG-001-2")
    done = services_telemetryops.activate_data_logger(seeded_engine, "r8telemetryops1", "boss")
    assert done["state"] == "active"


def test_activate_alarm_threshold_gate(seeded_engine: Engine) -> None:
    make_alarm_threshold(seeded_engine, "r8telemetryops2bad", warn_value="90")
    with assert_refusal("threshold_unordered"):
        services_telemetryops.activate_alarm_threshold(seeded_engine, "r8telemetryops2bad", "boss")
    make_alarm_threshold(seeded_engine, "r8telemetryops2", metric="inverter_temp_c-2")
    done = services_telemetryops.activate_alarm_threshold(seeded_engine, "r8telemetryops2", "boss")
    assert done["state"] == "active"


def test_accept_telemetry_gap_gate(seeded_engine: Engine) -> None:
    make_telemetry_gap(seeded_engine, "r8telemetryops3bad", backfilled_minutes="10")
    seeded_engine.transition("telemetry_gap", "r8telemetryops3bad", "backfilled", "boss")
    with assert_refusal("gap_not_backfilled"):
        services_telemetryops.accept_telemetry_gap(seeded_engine, "r8telemetryops3bad", "boss")
    make_telemetry_gap(seeded_engine, "r8telemetryops3", gap_start="2027-08-15")
    seeded_engine.transition("telemetry_gap", "r8telemetryops3", "backfilled", "boss")
    done = services_telemetryops.accept_telemetry_gap(seeded_engine, "r8telemetryops3", "boss")
    assert done["state"] == "accepted"


def test_activate_scada_point_gate(seeded_engine: Engine) -> None:
    make_scada_point(seeded_engine, "r8telemetryops4bad", scan_seconds="0")
    with assert_refusal("scada_point_invalid"):
        services_telemetryops.activate_scada_point(seeded_engine, "r8telemetryops4bad", "boss")
    make_scada_point(seeded_engine, "r8telemetryops4", point_ref="SCADA.PV.POWER-2")
    done = services_telemetryops.activate_scada_point(seeded_engine, "r8telemetryops4", "boss")
    assert done["state"] == "active"
