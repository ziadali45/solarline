"""Export operations workflows: Export metering, curtailment instructions and grid
compliance keep export lawful."""

from __future__ import annotations

from solarline import workflow

record_export_meter_reading = workflow.field_gate(
    "finance.manage export_meter_reading drafted recorded export_kwh > "
    "export_capacity_kwh export_over_capacity|export kilowatt hours above export "
    "capacity"
)

acknowledge_curtailment_instruction_log = workflow.field_gate(
    "ops.manage curtailment_instruction_log received acknowledged "
    "instructions_followed < instructions_received "
    "curtailment_instructions_missed|curtailment instructions followed below "
    "instructions received"
)

certify_grid_compliance_certificate = workflow.field_gate(
    "engineering.manage grid_compliance_certificate draft certified "
    "compliance_score_bp < compliance_minimum_bp grid_compliance_short|grid "
    "compliance score below the minimum"
)

dispatch_reactive_power_dispatch = workflow.field_gate(
    "engineering.manage reactive_power_dispatch pending dispatched reactive_kvar "
    "> reactive_limit_kvar reactive_power_over|reactive power above the dispatch "
    "limit"
)

review_frequency_response_event = workflow.field_gate(
    "engineering.manage frequency_response_event booked reviewed "
    "response_seconds > response_deadline_seconds "
    "frequency_response_late|frequency response slower than the deadline"
)

investigate_export_limit_breach_review = workflow.field_gate(
    "ops.manage export_limit_breach_review open investigated peak_export_kw > "
    "export_limit_kw peak_export_over_limit|peak export above the export limit"
)

approve_connection_agreement_renewal = workflow.field_gate(
    "commercial.manage connection_agreement_renewal pending approved "
    "clauses_agreed < clauses_required connection_clauses_short|connection "
    "clauses agreed below clauses required"
)

send_outage_notification_dispatch = workflow.field_gate(
    "ops.manage outage_notification_dispatch drafted sent notices_sent < "
    "notices_required outage_notices_short|outage notices sent below notices "
    "required"
)

pass_ramp_rate_assessment = workflow.field_gate(
    "engineering.manage ramp_rate_assessment booked passed ramp_kw_per_minute > "
    "ramp_limit_kw_per_minute ramp_rate_over|ramp rate above the limit"
)

verify_power_quality_survey = workflow.field_gate(
    "engineering.manage power_quality_survey planned verified "
    "harmonic_distortion_bp > distortion_limit_bp "
    "harmonic_distortion_over|harmonic distortion above the limit"
)
