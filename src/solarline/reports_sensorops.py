"""
Sensor operations book: Pyranometer calibration, anemometer checks and sensor drift
reviews keep data true.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def sensorops_book(store: store.Store, as_of: str) -> Book:
    """Sensor operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "pyranometer_drift_bp pyranometer_calibration sum:drift_bp passed",
        "anemometer_reading_kmh anemometer_check_record sum:reading_kmh verified",
        "temp_sensors_checked temperature_sensor_audit sum:sensors_checked reviewed",
        "sensor_cleaning_cost_cents soiling_sensor_cleaning sum:cost_cents completed",
        "logger_cost_cents data_logger_service sum:cost_cents completed",
    )
