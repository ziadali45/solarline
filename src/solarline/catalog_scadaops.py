"""
SCADA operations: Alarms, historian backfills and tag mapping keep plant data
trustworthy.
"""

from __future__ import annotations

from solarline import declarations

SCADA_ALARM_TRIAGE = declarations.site_chain(
    "ops",
    "scada_alarm_triage",
    ("int:alarms_triaged", "int:alarms_raised", "day:triaged_on", "text:shift_ref"),
    ("open", "completed", "closed"),
)

HISTORIAN_DATA_BACKFILL = declarations.site_chain(
    "engineering",
    "historian_data_backfill",
    (
        "int:records_backfilled",
        "int:records_missing",
        "day:backfilled_on",
        "bp:backfill_completeness_bp",
    ),
    ("planned", "verified", "closed"),
)

RTU_POLLING_AUDIT = declarations.site_chain(
    "engineering",
    "rtu_polling_audit",
    ("int:rtus_polled", "int:rtus_registered", "day:polled_on", "int:failed_polls"),
    ("scheduled", "passed", "closed"),
)

SCADA_TIME_SYNC_CHECK = declarations.site_chain(
    "engineering",
    "scada_time_sync_check",
    ("int:clock_drift_ms", "int:drift_limit_ms", "day:synced_on", "text:ntp_ref"),
    ("planned", "validated", "closed"),
)

TAG_MAPPING_REVIEW = declarations.site_chain(
    "engineering",
    "tag_mapping_review",
    ("int:mapping_errors", "int:mapping_error_limit", "day:reviewed_on", "text:plant_ref"),
    ("draft", "reviewed", "filed"),
)

NETWORK_LATENCY_PROBE = declarations.site_chain(
    "engineering",
    "network_latency_probe",
    ("int:latency_ms", "int:latency_limit_ms", "day:probed_on", "text:link_ref"),
    ("booked", "measured", "filed"),
)

DATA_COMPLETENESS_REPORT = declarations.site_chain(
    "ops",
    "data_completeness_report",
    (
        "bp:completeness_score_bp",
        "bp:completeness_target_bp",
        "day:reported_on",
        "int:tags_reported",
    ),
    ("draft", "published", "archived"),
)

INVERTER_CONTROL_COMMAND = declarations.site_chain(
    "ops",
    "inverter_control_command",
    (
        "int:commands_acknowledged",
        "int:commands_issued",
        "day:commanded_on",
        "enum:command_type:curtail|restart|setpoint",
    ),
    ("pending", "dispatched", "closed"),
)

SCADA_ACCESS_REVIEW = declarations.site_chain(
    "commercial",
    "scada_access_review",
    (
        "int:accounts_reviewed",
        "int:accounts_due_review",
        "day:due_on",
        "cents:access_audit_cost_cents",
    ),
    ("open", "approved", "closed"),
)

ALARM_THRESHOLD_TUNING = declarations.site_chain(
    "engineering",
    "alarm_threshold_tuning",
    ("int:threshold_changes", "int:changes_approved", "day:tuned_on", "text:engineer_ref"),
    ("draft", "authorised", "applied"),
)

ENTITIES = (
    SCADA_ALARM_TRIAGE,
    HISTORIAN_DATA_BACKFILL,
    RTU_POLLING_AUDIT,
    SCADA_TIME_SYNC_CHECK,
    TAG_MAPPING_REVIEW,
    NETWORK_LATENCY_PROBE,
    DATA_COMPLETENESS_REPORT,
    INVERTER_CONTROL_COMMAND,
    SCADA_ACCESS_REVIEW,
    ALARM_THRESHOLD_TUNING,
)
