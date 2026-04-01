"""SCADA operations workflows: Alarms, historian backfills and tag mapping keep plant data
trustworthy."""

from __future__ import annotations

from solarline import workflow

complete_scada_alarm_triage = workflow.field_gate(
    "ops.manage scada_alarm_triage open completed alarms_triaged < alarms_raised "
    "alarm_triage_short|alarms triaged below alarms raised"
)

verify_historian_data_backfill = workflow.field_gate(
    "engineering.manage historian_data_backfill planned verified "
    "records_backfilled < records_missing historian_backfill_short|historian "
    "records backfilled below records missing"
)

pass_rtu_polling_audit = workflow.field_gate(
    "engineering.manage rtu_polling_audit scheduled passed rtus_polled < "
    "rtus_registered rtu_polling_short|RTUs polled below RTUs registered"
)

validate_scada_time_sync_check = workflow.field_gate(
    "engineering.manage scada_time_sync_check planned validated clock_drift_ms > "
    "drift_limit_ms clock_drift_over|SCADA clock drift above the limit"
)

review_tag_mapping_review = workflow.field_gate(
    "engineering.manage tag_mapping_review draft reviewed mapping_errors > "
    "mapping_error_limit tag_mapping_errors_over|tag mapping errors above the "
    "limit"
)

measure_network_latency_probe = workflow.field_gate(
    "engineering.manage network_latency_probe booked measured latency_ms > "
    "latency_limit_ms network_latency_over|network latency above the limit"
)

publish_data_completeness_report = workflow.field_gate(
    "ops.manage data_completeness_report draft published completeness_score_bp < "
    "completeness_target_bp data_completeness_short|data completeness score "
    "below target"
)

dispatch_inverter_control_command = workflow.field_gate(
    "ops.manage inverter_control_command pending dispatched "
    "commands_acknowledged < commands_issued control_commands_unacked|control "
    "commands acknowledged below commands issued"
)

approve_scada_access_review = workflow.field_gate(
    "commercial.manage scada_access_review open approved accounts_reviewed < "
    "accounts_due_review access_review_short|SCADA accounts reviewed below "
    "accounts due"
)

authorise_alarm_threshold_tuning = workflow.field_gate(
    "engineering.manage alarm_threshold_tuning draft authorised "
    "threshold_changes > changes_approved threshold_changes_over|alarm threshold "
    "changes above changes approved"
)
