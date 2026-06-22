"""
Sensor operations: Pyranometer calibration, anemometer checks and sensor drift reviews
keep data true.
"""

from __future__ import annotations

from solarline import declarations

PYRANOMETER_CALIBRATION = declarations.chain(
    "engineering",
    name="pyranometer_calibration",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "bp:drift_bp",
        "bp:drift_limit_bp",
        "day:calibrated_on",
        "text:lab_ref",
    ),
    states=("scheduled", "passed", "closed"),
    readonly_fields=("site_id", "drift_bp"),
    summary_fields=("site_id", "drift_bp", "drift_limit_bp", "calibrated_on"),
    unique_fields=("site_id", "calibrated_on"),
)

ANEMOMETER_CHECK_RECORD = declarations.chain(
    "ops",
    name="anemometer_check_record",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:reading_kmh",
        "int:reference_kmh",
        "day:checked_on",
        "text:inspector",
    ),
    states=("planned", "verified", "closed"),
    readonly_fields=("site_id", "reading_kmh"),
    summary_fields=("site_id", "reading_kmh", "reference_kmh", "checked_on"),
    unique_fields=("site_id", "checked_on"),
)

TEMPERATURE_SENSOR_AUDIT = declarations.chain(
    "engineering",
    name="temperature_sensor_audit",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:sensors_checked",
        "int:sensors_faulty",
        "day:audited_on",
        "text:audit_ref",
    ),
    states=("booked", "reviewed", "closed"),
    readonly_fields=("site_id", "sensors_checked"),
    summary_fields=("site_id", "sensors_checked", "sensors_faulty", "audited_on"),
    unique_fields=("site_id", "audited_on"),
)

SOILING_SENSOR_CLEANING = declarations.chain(
    "ops",
    name="soiling_sensor_cleaning",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:sensors_cleaned",
        "int:sensors_due",
        "day:due_on",
        "cents:cost_cents",
    ),
    states=("scheduled", "completed", "closed"),
    readonly_fields=("site_id", "sensors_cleaned"),
    summary_fields=("site_id", "sensors_cleaned", "sensors_due", "due_on"),
    unique_fields=("site_id", "due_on"),
)

DATA_LOGGER_SERVICE = declarations.chain(
    "ops",
    name="data_logger_service",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:loggers_serviced",
        "int:loggers_due",
        "day:due_on",
        "cents:cost_cents",
    ),
    states=("open", "completed", "closed"),
    readonly_fields=("site_id", "loggers_serviced"),
    summary_fields=("site_id", "loggers_serviced", "loggers_due", "due_on"),
    unique_fields=("site_id", "due_on"),
)

ENTITIES = (
    PYRANOMETER_CALIBRATION,
    ANEMOMETER_CHECK_RECORD,
    TEMPERATURE_SENSOR_AUDIT,
    SOILING_SENSOR_CLEANING,
    DATA_LOGGER_SERVICE,
)
