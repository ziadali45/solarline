"""Sensor operations workflow gates assert outcomes."""

from solarline import services_sensorops
from solarline.engine import Engine
from tests import conftest as _conftest
from tests.conftest import assert_refusal

make_pyranometer_calibration = _conftest.make_pyranometer_calibration
make_anemometer_check_record = _conftest.make_anemometer_check_record
make_temperature_sensor_audit = _conftest.make_temperature_sensor_audit
make_soiling_sensor_cleaning = _conftest.make_soiling_sensor_cleaning
make_data_logger_service = _conftest.make_data_logger_service


def test_pass_pyranometer_calibration_gate(seeded_engine: Engine) -> None:
    make_pyranometer_calibration(seeded_engine, "r10sensorops1bad", drift_bp="520")
    with assert_refusal("sensor_drift_over"):
        services_sensorops.pass_pyranometer_calibration(seeded_engine, "r10sensorops1bad", "boss")
    make_pyranometer_calibration(seeded_engine, "r10sensorops1", calibrated_on="2027-12-20")
    done = services_sensorops.pass_pyranometer_calibration(seeded_engine, "r10sensorops1", "boss")
    assert done["state"] == "passed"


def test_verify_anemometer_check_record_gate(seeded_engine: Engine) -> None:
    make_anemometer_check_record(seeded_engine, "r10sensorops2bad", reading_kmh="61")
    with assert_refusal("anemometer_over_reading"):
        services_sensorops.verify_anemometer_check_record(seeded_engine, "r10sensorops2bad", "boss")
    make_anemometer_check_record(seeded_engine, "r10sensorops2", checked_on="2027-12-22")
    done = services_sensorops.verify_anemometer_check_record(seeded_engine, "r10sensorops2", "boss")
    assert done["state"] == "verified"


def test_review_temperature_sensor_audit_gate(seeded_engine: Engine) -> None:
    make_temperature_sensor_audit(seeded_engine, "r10sensorops3bad", sensors_faulty="60")
    with assert_refusal("faulty_sensors_over"):
        services_sensorops.review_temperature_sensor_audit(
            seeded_engine, "r10sensorops3bad", "boss"
        )
    make_temperature_sensor_audit(seeded_engine, "r10sensorops3", audited_on="2027-12-24")
    done = services_sensorops.review_temperature_sensor_audit(
        seeded_engine, "r10sensorops3", "boss"
    )
    assert done["state"] == "reviewed"


def test_complete_soiling_sensor_cleaning_gate(seeded_engine: Engine) -> None:
    make_soiling_sensor_cleaning(seeded_engine, "r10sensorops4bad", sensors_cleaned="6")
    with assert_refusal("sensor_cleaning_short"):
        services_sensorops.complete_soiling_sensor_cleaning(
            seeded_engine, "r10sensorops4bad", "boss"
        )
    make_soiling_sensor_cleaning(seeded_engine, "r10sensorops4", due_on="2028-01-06")
    done = services_sensorops.complete_soiling_sensor_cleaning(
        seeded_engine, "r10sensorops4", "boss"
    )
    assert done["state"] == "completed"


def test_complete_data_logger_service_gate(seeded_engine: Engine) -> None:
    make_data_logger_service(seeded_engine, "r10sensorops5bad", loggers_serviced="4")
    with assert_refusal("logger_service_short"):
        services_sensorops.complete_data_logger_service(seeded_engine, "r10sensorops5bad", "boss")
    make_data_logger_service(seeded_engine, "r10sensorops5", due_on="2028-01-07")
    done = services_sensorops.complete_data_logger_service(seeded_engine, "r10sensorops5", "boss")
    assert done["state"] == "completed"
