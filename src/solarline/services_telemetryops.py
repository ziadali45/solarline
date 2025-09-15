"""
Telemetry operations workflows: Loggers, alarm thresholds, data gaps and SCADA points
keep monitoring honest about what it saw.
"""

from __future__ import annotations

from solarline import workflow

activate_data_logger = workflow.gate(
    "engineering.manage",
    "data_logger",
    "installed",
    "active",
    lambda row: int(row["channels_used"]) > int(row["channel_count"]),
    "logger_channels_over",
    "channels used exceed logger capacity",
)

activate_alarm_threshold = workflow.gate(
    "engineering.manage",
    "alarm_threshold",
    "draft",
    "active",
    lambda row: int(row["warn_value"]) >= int(row["alarm_value"]) or int(row["hysteresis"]) <= 0,
    "threshold_unordered",
    "warn level not below alarm or no hysteresis",
)

accept_telemetry_gap = workflow.gate(
    "engineering.manage",
    "telemetry_gap",
    "backfilled",
    "accepted",
    lambda row: int(row["backfilled_minutes"]) < int(row["gap_minutes"]),
    "gap_not_backfilled",
    "backfill shorter than the gap",
)

activate_scada_point = workflow.gate(
    "engineering.manage",
    "scada_point",
    "configured",
    "active",
    lambda row: int(row["scan_seconds"]) <= 0 or int(row["deadband_bp"]) > 1000,
    "scada_point_invalid",
    "scan interval empty or deadband over tenth",
)
