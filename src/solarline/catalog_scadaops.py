"""
SCADA operations: Alarms, historian backfills and tag mapping keep plant data
trustworthy.
"""

from __future__ import annotations

from solarline import declarations

SCADA_ALARM_TRIAGE = declarations.chain(
    "ops",
    name="scada_alarm_triage",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:alarms_triaged",
        "int:alarms_raised",
        "day:triaged_on",
        "text:shift_ref",
    ),
    states=("open", "completed", "closed"),
    readonly_fields=("site_id", "alarms_triaged"),
    summary_fields=("site_id", "alarms_triaged", "alarms_raised", "triaged_on"),
    unique_fields=("site_id", "triaged_on"),
)

HISTORIAN_DATA_BACKFILL = declarations.chain(
    "engineering",
    name="historian_data_backfill",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:records_backfilled",
        "int:records_missing",
        "day:backfilled_on",
        "bp:backfill_completeness_bp",
    ),
    states=("planned", "verified", "closed"),
    readonly_fields=("site_id", "records_backfilled"),
    summary_fields=("site_id", "records_backfilled", "records_missing", "backfilled_on"),
    unique_fields=("site_id", "backfilled_on"),
)

RTU_POLLING_AUDIT = declarations.chain(
    "engineering",
    name="rtu_polling_audit",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:rtus_polled",
        "int:rtus_registered",
        "day:polled_on",
        "int:failed_polls",
    ),
    states=("scheduled", "passed", "closed"),
    readonly_fields=("site_id", "rtus_polled"),
    summary_fields=("site_id", "rtus_polled", "rtus_registered", "polled_on"),
    unique_fields=("site_id", "polled_on"),
)

SCADA_TIME_SYNC_CHECK = declarations.chain(
    "engineering",
    name="scada_time_sync_check",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:clock_drift_ms",
        "int:drift_limit_ms",
        "day:synced_on",
        "text:ntp_ref",
    ),
    states=("planned", "validated", "closed"),
    readonly_fields=("site_id", "clock_drift_ms"),
    summary_fields=("site_id", "clock_drift_ms", "drift_limit_ms", "synced_on"),
    unique_fields=("site_id", "synced_on"),
)

TAG_MAPPING_REVIEW = declarations.chain(
    "engineering",
    name="tag_mapping_review",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:mapping_errors",
        "int:mapping_error_limit",
        "day:reviewed_on",
        "text:plant_ref",
    ),
    states=("draft", "reviewed", "filed"),
    readonly_fields=("site_id", "mapping_errors"),
    summary_fields=("site_id", "mapping_errors", "mapping_error_limit", "reviewed_on"),
    unique_fields=("site_id", "reviewed_on"),
)

NETWORK_LATENCY_PROBE = declarations.chain(
    "engineering",
    name="network_latency_probe",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:latency_ms",
        "int:latency_limit_ms",
        "day:probed_on",
        "text:link_ref",
    ),
    states=("booked", "measured", "filed"),
    readonly_fields=("site_id", "latency_ms"),
    summary_fields=("site_id", "latency_ms", "latency_limit_ms", "probed_on"),
    unique_fields=("site_id", "probed_on"),
)

DATA_COMPLETENESS_REPORT = declarations.chain(
    "ops",
    name="data_completeness_report",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "bp:completeness_score_bp",
        "bp:completeness_target_bp",
        "day:reported_on",
        "int:tags_reported",
    ),
    states=("draft", "published", "archived"),
    readonly_fields=("site_id", "completeness_score_bp"),
    summary_fields=("site_id", "completeness_score_bp", "completeness_target_bp", "reported_on"),
    unique_fields=("site_id", "reported_on"),
)

INVERTER_CONTROL_COMMAND = declarations.chain(
    "ops",
    name="inverter_control_command",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:commands_acknowledged",
        "int:commands_issued",
        "day:commanded_on",
        "enum:command_type:curtail|restart|setpoint",
    ),
    states=("pending", "dispatched", "closed"),
    readonly_fields=("site_id", "commands_acknowledged"),
    summary_fields=("site_id", "commands_acknowledged", "commands_issued", "commanded_on"),
    unique_fields=("site_id", "commanded_on"),
)

SCADA_ACCESS_REVIEW = declarations.chain(
    "commercial",
    name="scada_access_review",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:accounts_reviewed",
        "int:accounts_due_review",
        "day:due_on",
        "cents:access_audit_cost_cents",
    ),
    states=("open", "approved", "closed"),
    readonly_fields=("site_id", "accounts_reviewed"),
    summary_fields=("site_id", "accounts_reviewed", "accounts_due_review", "due_on"),
    unique_fields=("site_id", "due_on"),
)

ALARM_THRESHOLD_TUNING = declarations.chain(
    "engineering",
    name="alarm_threshold_tuning",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:threshold_changes",
        "int:changes_approved",
        "day:tuned_on",
        "text:engineer_ref",
    ),
    states=("draft", "authorised", "applied"),
    readonly_fields=("site_id", "threshold_changes"),
    summary_fields=("site_id", "threshold_changes", "changes_approved", "tuned_on"),
    unique_fields=("site_id", "tuned_on"),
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
