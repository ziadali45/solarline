"""
Export operations workflows: Export metering, curtailment instructions and grid
compliance keep export lawful.
"""

from __future__ import annotations

from solarline import workflow

record_export_meter_reading = workflow.gate(
    "finance.manage",
    "export_meter_reading",
    "drafted",
    "recorded",
    lambda row: int(row["export_kwh"]) > int(row["export_capacity_kwh"]),
    "export_over_capacity",
    "export kilowatt hours above export capacity",
)

acknowledge_curtailment_instruction_log = workflow.gate(
    "ops.manage",
    "curtailment_instruction_log",
    "received",
    "acknowledged",
    lambda row: int(row["instructions_followed"]) < int(row["instructions_received"]),
    "curtailment_instructions_missed",
    "curtailment instructions followed below instructions received",
)

certify_grid_compliance_certificate = workflow.gate(
    "engineering.manage",
    "grid_compliance_certificate",
    "draft",
    "certified",
    lambda row: int(row["compliance_score_bp"]) < int(row["compliance_minimum_bp"]),
    "grid_compliance_short",
    "grid compliance score below the minimum",
)

dispatch_reactive_power_dispatch = workflow.gate(
    "engineering.manage",
    "reactive_power_dispatch",
    "pending",
    "dispatched",
    lambda row: int(row["reactive_kvar"]) > int(row["reactive_limit_kvar"]),
    "reactive_power_over",
    "reactive power above the dispatch limit",
)

review_frequency_response_event = workflow.gate(
    "engineering.manage",
    "frequency_response_event",
    "booked",
    "reviewed",
    lambda row: int(row["response_seconds"]) > int(row["response_deadline_seconds"]),
    "frequency_response_late",
    "frequency response slower than the deadline",
)

investigate_export_limit_breach_review = workflow.gate(
    "ops.manage",
    "export_limit_breach_review",
    "open",
    "investigated",
    lambda row: int(row["peak_export_kw"]) > int(row["export_limit_kw"]),
    "peak_export_over_limit",
    "peak export above the export limit",
)

approve_connection_agreement_renewal = workflow.gate(
    "commercial.manage",
    "connection_agreement_renewal",
    "pending",
    "approved",
    lambda row: int(row["clauses_agreed"]) < int(row["clauses_required"]),
    "connection_clauses_short",
    "connection clauses agreed below clauses required",
)

send_outage_notification_dispatch = workflow.gate(
    "ops.manage",
    "outage_notification_dispatch",
    "drafted",
    "sent",
    lambda row: int(row["notices_sent"]) < int(row["notices_required"]),
    "outage_notices_short",
    "outage notices sent below notices required",
)

pass_ramp_rate_assessment = workflow.gate(
    "engineering.manage",
    "ramp_rate_assessment",
    "booked",
    "passed",
    lambda row: int(row["ramp_kw_per_minute"]) > int(row["ramp_limit_kw_per_minute"]),
    "ramp_rate_over",
    "ramp rate above the limit",
)

verify_power_quality_survey = workflow.gate(
    "engineering.manage",
    "power_quality_survey",
    "planned",
    "verified",
    lambda row: int(row["harmonic_distortion_bp"]) > int(row["distortion_limit_bp"]),
    "harmonic_distortion_over",
    "harmonic distortion above the limit",
)
