"""
Export operations: Export metering, curtailment instructions and grid compliance keep
export lawful.
"""

from __future__ import annotations

from solarline import declarations

EXPORT_METER_READING = declarations.site_chain(
    "finance",
    "export_meter_reading",
    ("int:export_kwh", "int:export_capacity_kwh", "day:read_on", "text:meter_ref"),
    ("drafted", "recorded", "filed"),
)

CURTAILMENT_INSTRUCTION_LOG = declarations.site_chain(
    "ops",
    "curtailment_instruction_log",
    (
        "int:instructions_followed",
        "int:instructions_received",
        "day:instructed_on",
        "int:curtailed_kw",
    ),
    ("received", "acknowledged", "closed"),
)

GRID_COMPLIANCE_CERTIFICATE = declarations.site_chain(
    "engineering",
    "grid_compliance_certificate",
    ("bp:compliance_score_bp", "bp:compliance_minimum_bp", "day:certified_on", "text:standard_ref"),
    ("draft", "certified", "filed"),
)

REACTIVE_POWER_DISPATCH = declarations.site_chain(
    "engineering",
    "reactive_power_dispatch",
    (
        "int:reactive_kvar",
        "int:reactive_limit_kvar",
        "day:dispatched_on",
        "enum:power_mode:leading|lagging",
    ),
    ("pending", "dispatched", "closed"),
)

FREQUENCY_RESPONSE_EVENT = declarations.site_chain(
    "engineering",
    "frequency_response_event",
    (
        "int:response_seconds",
        "int:response_deadline_seconds",
        "day:responded_on",
        "int:frequency_millihertz",
    ),
    ("booked", "reviewed", "closed"),
)

EXPORT_LIMIT_BREACH_REVIEW = declarations.site_chain(
    "ops",
    "export_limit_breach_review",
    ("int:peak_export_kw", "int:export_limit_kw", "day:reviewed_on", "text:feeder_ref"),
    ("open", "investigated", "closed"),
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

RAMP_RATE_ASSESSMENT = declarations.site_chain(
    "engineering",
    "ramp_rate_assessment",
    (
        "int:ramp_kw_per_minute",
        "int:ramp_limit_kw_per_minute",
        "day:assessed_on",
        "bp:ramp_compliance_bp",
    ),
    ("booked", "passed", "filed"),
)

POWER_QUALITY_SURVEY = declarations.site_chain(
    "engineering",
    "power_quality_survey",
    ("bp:harmonic_distortion_bp", "bp:distortion_limit_bp", "day:measured_on", "text:analyser_ref"),
    ("planned", "verified", "closed"),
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
