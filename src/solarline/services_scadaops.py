"""
SCADA operations workflows: Alarms, historian backfills and tag mapping keep plant data
trustworthy.
"""

from __future__ import annotations

from solarline import workflow

complete_scada_alarm_triage = workflow.gate(
    "ops.manage",
    "scada_alarm_triage",
    "open",
    "completed",
    lambda row: int(row["alarms_triaged"]) < int(row["alarms_raised"]),
    "alarm_triage_short",
    "alarms triaged below alarms raised",
)

verify_historian_data_backfill = workflow.gate(
    "engineering.manage",
    "historian_data_backfill",
    "planned",
    "verified",
    lambda row: int(row["records_backfilled"]) < int(row["records_missing"]),
    "historian_backfill_short",
    "historian records backfilled below records missing",
)

pass_rtu_polling_audit = workflow.gate(
    "engineering.manage",
    "rtu_polling_audit",
    "scheduled",
    "passed",
    lambda row: int(row["rtus_polled"]) < int(row["rtus_registered"]),
    "rtu_polling_short",
    "RTUs polled below RTUs registered",
)

validate_scada_time_sync_check = workflow.gate(
    "engineering.manage",
    "scada_time_sync_check",
    "planned",
    "validated",
    lambda row: int(row["clock_drift_ms"]) > int(row["drift_limit_ms"]),
    "clock_drift_over",
    "SCADA clock drift above the limit",
)

review_tag_mapping_review = workflow.gate(
    "engineering.manage",
    "tag_mapping_review",
    "draft",
    "reviewed",
    lambda row: int(row["mapping_errors"]) > int(row["mapping_error_limit"]),
    "tag_mapping_errors_over",
    "tag mapping errors above the limit",
)

measure_network_latency_probe = workflow.gate(
    "engineering.manage",
    "network_latency_probe",
    "booked",
    "measured",
    lambda row: int(row["latency_ms"]) > int(row["latency_limit_ms"]),
    "network_latency_over",
    "network latency above the limit",
)

publish_data_completeness_report = workflow.gate(
    "ops.manage",
    "data_completeness_report",
    "draft",
    "published",
    lambda row: int(row["completeness_score_bp"]) < int(row["completeness_target_bp"]),
    "data_completeness_short",
    "data completeness score below target",
)

dispatch_inverter_control_command = workflow.gate(
    "ops.manage",
    "inverter_control_command",
    "pending",
    "dispatched",
    lambda row: int(row["commands_acknowledged"]) < int(row["commands_issued"]),
    "control_commands_unacked",
    "control commands acknowledged below commands issued",
)

approve_scada_access_review = workflow.gate(
    "commercial.manage",
    "scada_access_review",
    "open",
    "approved",
    lambda row: int(row["accounts_reviewed"]) < int(row["accounts_due_review"]),
    "access_review_short",
    "SCADA accounts reviewed below accounts due",
)

authorise_alarm_threshold_tuning = workflow.gate(
    "engineering.manage",
    "alarm_threshold_tuning",
    "draft",
    "authorised",
    lambda row: int(row["threshold_changes"]) > int(row["changes_approved"]),
    "threshold_changes_over",
    "alarm threshold changes above changes approved",
)
