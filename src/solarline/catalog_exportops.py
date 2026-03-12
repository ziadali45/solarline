"""
Export operations: Export metering, curtailment instructions and grid compliance keep
export lawful.
"""

from __future__ import annotations

from solarline import declarations

EXPORT_METER_READING = declarations.chain(
    "finance",
    name="export_meter_reading",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:export_kwh",
        "int:export_capacity_kwh",
        "day:read_on",
        "text:meter_ref",
    ),
    states=("drafted", "recorded", "filed"),
    readonly_fields=("site_id", "export_kwh"),
    summary_fields=("site_id", "export_kwh", "export_capacity_kwh", "read_on"),
    unique_fields=("site_id", "read_on"),
)

CURTAILMENT_INSTRUCTION_LOG = declarations.chain(
    "ops",
    name="curtailment_instruction_log",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:instructions_followed",
        "int:instructions_received",
        "day:instructed_on",
        "int:curtailed_kw",
    ),
    states=("received", "acknowledged", "closed"),
    readonly_fields=("site_id", "instructions_followed"),
    summary_fields=("site_id", "instructions_followed", "instructions_received", "instructed_on"),
    unique_fields=("site_id", "instructed_on"),
)

GRID_COMPLIANCE_CERTIFICATE = declarations.chain(
    "engineering",
    name="grid_compliance_certificate",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "bp:compliance_score_bp",
        "bp:compliance_minimum_bp",
        "day:certified_on",
        "text:standard_ref",
    ),
    states=("draft", "certified", "filed"),
    readonly_fields=("site_id", "compliance_score_bp"),
    summary_fields=("site_id", "compliance_score_bp", "compliance_minimum_bp", "certified_on"),
    unique_fields=("site_id", "certified_on"),
)

REACTIVE_POWER_DISPATCH = declarations.chain(
    "engineering",
    name="reactive_power_dispatch",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:reactive_kvar",
        "int:reactive_limit_kvar",
        "day:dispatched_on",
        "enum:power_mode:leading|lagging",
    ),
    states=("pending", "dispatched", "closed"),
    readonly_fields=("site_id", "reactive_kvar"),
    summary_fields=("site_id", "reactive_kvar", "reactive_limit_kvar", "dispatched_on"),
    unique_fields=("site_id", "dispatched_on"),
)

FREQUENCY_RESPONSE_EVENT = declarations.chain(
    "engineering",
    name="frequency_response_event",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:response_seconds",
        "int:response_deadline_seconds",
        "day:responded_on",
        "int:frequency_millihertz",
    ),
    states=("booked", "reviewed", "closed"),
    readonly_fields=("site_id", "response_seconds"),
    summary_fields=("site_id", "response_seconds", "response_deadline_seconds", "responded_on"),
    unique_fields=("site_id", "responded_on"),
)

EXPORT_LIMIT_BREACH_REVIEW = declarations.chain(
    "ops",
    name="export_limit_breach_review",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:peak_export_kw",
        "int:export_limit_kw",
        "day:reviewed_on",
        "text:feeder_ref",
    ),
    states=("open", "investigated", "closed"),
    readonly_fields=("site_id", "peak_export_kw"),
    summary_fields=("site_id", "peak_export_kw", "export_limit_kw", "reviewed_on"),
    unique_fields=("site_id", "reviewed_on"),
)

CONNECTION_AGREEMENT_RENEWAL = declarations.chain(
    "commercial",
    name="connection_agreement_renewal",
    fields=declarations.field_spec(
        "ref:customer_id:customer",
        "int:clauses_agreed",
        "int:clauses_required",
        "day:due_on",
        "cents:legal_cost_cents",
    ),
    states=("pending", "approved", "filed"),
    readonly_fields=("customer_id", "clauses_agreed"),
    summary_fields=("customer_id", "clauses_agreed", "clauses_required", "due_on"),
    unique_fields=("customer_id", "due_on"),
)

OUTAGE_NOTIFICATION_DISPATCH = declarations.chain(
    "ops",
    name="outage_notification_dispatch",
    fields=declarations.field_spec(
        "ref:customer_id:customer",
        "int:notices_sent",
        "int:notices_required",
        "day:notified_on",
        "text:channel_ref",
    ),
    states=("drafted", "sent", "closed"),
    readonly_fields=("customer_id", "notices_sent"),
    summary_fields=("customer_id", "notices_sent", "notices_required", "notified_on"),
    unique_fields=("customer_id", "notified_on"),
)

RAMP_RATE_ASSESSMENT = declarations.chain(
    "engineering",
    name="ramp_rate_assessment",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:ramp_kw_per_minute",
        "int:ramp_limit_kw_per_minute",
        "day:assessed_on",
        "bp:ramp_compliance_bp",
    ),
    states=("booked", "passed", "filed"),
    readonly_fields=("site_id", "ramp_kw_per_minute"),
    summary_fields=("site_id", "ramp_kw_per_minute", "ramp_limit_kw_per_minute", "assessed_on"),
    unique_fields=("site_id", "assessed_on"),
)

POWER_QUALITY_SURVEY = declarations.chain(
    "engineering",
    name="power_quality_survey",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "bp:harmonic_distortion_bp",
        "bp:distortion_limit_bp",
        "day:measured_on",
        "text:analyser_ref",
    ),
    states=("planned", "verified", "closed"),
    readonly_fields=("site_id", "harmonic_distortion_bp"),
    summary_fields=("site_id", "harmonic_distortion_bp", "distortion_limit_bp", "measured_on"),
    unique_fields=("site_id", "measured_on"),
)

ENTITIES = (
    EXPORT_METER_READING,
    CURTAILMENT_INSTRUCTION_LOG,
    GRID_COMPLIANCE_CERTIFICATE,
    REACTIVE_POWER_DISPATCH,
    FREQUENCY_RESPONSE_EVENT,
    EXPORT_LIMIT_BREACH_REVIEW,
    CONNECTION_AGREEMENT_RENEWAL,
    OUTAGE_NOTIFICATION_DISPATCH,
    RAMP_RATE_ASSESSMENT,
    POWER_QUALITY_SURVEY,
)
