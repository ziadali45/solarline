"""Sensor operations book, checks and CLI assert outcomes."""

from solarline import reports, services_sensorops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_anemometer_check_record,
    make_data_logger_service,
    make_pyranometer_calibration,
    make_soiling_sensor_cleaning,
    make_temperature_sensor_audit,
)


def _seed_sensorops(engine: Engine) -> None:
    make_pyranometer_calibration(engine, "r10sensorops1")
    services_sensorops.pass_pyranometer_calibration(engine, "r10sensorops1", "boss")
    make_anemometer_check_record(engine, "r10sensorops2")
    services_sensorops.verify_anemometer_check_record(engine, "r10sensorops2", "boss")
    make_temperature_sensor_audit(engine, "r10sensorops3")
    services_sensorops.review_temperature_sensor_audit(engine, "r10sensorops3", "boss")
    make_soiling_sensor_cleaning(engine, "r10sensorops4")
    services_sensorops.complete_soiling_sensor_cleaning(engine, "r10sensorops4", "boss")
    make_data_logger_service(engine, "r10sensorops5")
    services_sensorops.complete_data_logger_service(engine, "r10sensorops5", "boss")


def test_sensorops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_sensorops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "sensorops", "2027-12-31")
    assert book["pyranometer_drift_bp"] == 140
    assert book["anemometer_reading_kmh"] == 38
    assert book["temp_sensors_checked"] == 44
    assert book["sensor_cleaning_cost_cents"] == 150000
    assert book["logger_cost_cents"] == 230000


def test_sensorops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_sensorops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "passed_sensor_drift_over",
            "verified_anemometer_over",
            "reviewed_faulty_sensors_over",
            "completed_sensor_cleaning_short",
            "completed_logger_short",
        ),
    )
    store.execute("UPDATE pyranometer_calibration SET drift_bp = 520 WHERE id = 'r10sensorops1'")
    assert "passed_sensor_drift_over" in failing_checks(store)


def test_sensorops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(
        seeded_engine, make_pyranometer_calibration, "r10sensorops1", "pyranometer_calibration"
    )
    assert_duplicate(
        seeded_engine, make_anemometer_check_record, "r10sensorops2", "anemometer_check_record"
    )
    assert_duplicate(
        seeded_engine, make_temperature_sensor_audit, "r10sensorops3", "temperature_sensor_audit"
    )
    assert_duplicate(
        seeded_engine, make_soiling_sensor_cleaning, "r10sensorops4", "soiling_sensor_cleaning"
    )
    assert_duplicate(
        seeded_engine, make_data_logger_service, "r10sensorops5", "data_logger_service"
    )


def test_sensorops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "sensorops",
        (
            "pyranometer_calibration",
            "anemometer_check_record",
            "temperature_sensor_audit",
            "soiling_sensor_cleaning",
            "data_logger_service",
        ),
        (
            "pyranometer_drift_bp",
            "anemometer_reading_kmh",
            "temp_sensors_checked",
            "sensor_cleaning_cost_cents",
            "logger_cost_cents",
        ),
    )
