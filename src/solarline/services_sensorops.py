"""
Sensor operations workflows: Pyranometer calibration, anemometer checks and sensor drift
reviews keep data true.
"""

from __future__ import annotations

from solarline import workflow

pass_pyranometer_calibration = workflow.field_gate(
    "engineering.manage pyranometer_calibration scheduled passed drift_bp > "
    "drift_limit_bp sensor_drift_over|pyranometer drift above calibration limit"
)

verify_anemometer_check_record = workflow.field_gate(
    "ops.manage anemometer_check_record planned verified reading_kmh > "
    "reference_kmh anemometer_over_reading|anemometer reading above reference"
)

review_temperature_sensor_audit = workflow.field_gate(
    "engineering.manage temperature_sensor_audit booked reviewed sensors_faulty "
    "> sensors_checked faulty_sensors_over|faulty sensors above sensors checked"
)

complete_soiling_sensor_cleaning = workflow.field_gate(
    "ops.manage soiling_sensor_cleaning scheduled completed sensors_cleaned < "
    "sensors_due sensor_cleaning_short|sensors cleaned below sensors due"
)

complete_data_logger_service = workflow.field_gate(
    "ops.manage data_logger_service open completed loggers_serviced < "
    "loggers_due logger_service_short|loggers serviced below loggers due"
)
