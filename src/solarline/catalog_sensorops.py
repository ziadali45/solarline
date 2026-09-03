"""
Sensor operations: Pyranometer calibration, anemometer checks and sensor drift reviews
keep data true.
"""

from __future__ import annotations

from solarline import declarations

PYRANOMETER_CALIBRATION = declarations.site_chain(
    "engineering",
    "pyranometer_calibration",
    ("bp:drift_bp", "bp:drift_limit_bp", "day:calibrated_on", "text:lab_ref"),
    ("scheduled", "passed", "closed"),
)

ANEMOMETER_CHECK_RECORD = declarations.site_chain(
    "ops",
    "anemometer_check_record",
    ("int:reading_kmh", "int:reference_kmh", "day:checked_on", "text:inspector"),
    ("planned", "verified", "closed"),
)

TEMPERATURE_SENSOR_AUDIT = declarations.site_chain(
    "engineering",
    "temperature_sensor_audit",
    ("int:sensors_checked", "int:sensors_faulty", "day:audited_on", "text:audit_ref"),
    ("booked", "reviewed", "closed"),
)

SOILING_SENSOR_CLEANING = declarations.site_chain(
    "ops",
    "soiling_sensor_cleaning",
    ("int:sensors_cleaned", "int:sensors_due", "day:due_on", "cents:cost_cents"),
    ("scheduled", "completed", "closed"),
)

DATA_LOGGER_SERVICE = declarations.site_chain(
    "ops",
    "data_logger_service",
    ("int:loggers_serviced", "int:loggers_due", "day:due_on", "cents:cost_cents"),
    ("open", "completed", "closed"),
)

ENTITIES = (
    PYRANOMETER_CALIBRATION,
    ANEMOMETER_CHECK_RECORD,
    TEMPERATURE_SENSOR_AUDIT,
    SOILING_SENSOR_CLEANING,
    DATA_LOGGER_SERVICE,
)
