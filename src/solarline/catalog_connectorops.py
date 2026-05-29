"""
Connector operations: Connector torque checks, mating audits and replacement batches
keep joints cool.
"""

from __future__ import annotations

from solarline import declarations

CONNECTOR_TORQUE_CHECK = declarations.chain(
    "ops",
    name="connector_torque_check",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:connectors_checked",
        "int:connectors_loose",
        "day:checked_on",
        "text:inspector",
    ),
    states=("planned", "passed", "closed"),
    readonly_fields=("site_id", "connectors_checked"),
    summary_fields=("site_id", "connectors_checked", "connectors_loose", "checked_on"),
    unique_fields=("site_id", "checked_on"),
)

MATING_AUDIT_RECORD = declarations.chain(
    "engineering",
    name="mating_audit_record",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:pairs_audited",
        "int:pairs_mismatched",
        "day:audited_on",
        "text:audit_ref",
    ),
    states=("booked", "reviewed", "closed"),
    readonly_fields=("site_id", "pairs_audited"),
    summary_fields=("site_id", "pairs_audited", "pairs_mismatched", "audited_on"),
    unique_fields=("site_id", "audited_on"),
)

CONNECTOR_REPLACEMENT_BATCH = declarations.chain(
    "ops",
    name="connector_replacement_batch",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:connectors_replaced",
        "int:connectors_due",
        "day:due_on",
        "cents:cost_cents",
    ),
    states=("open", "completed", "closed"),
    readonly_fields=("site_id", "connectors_replaced"),
    summary_fields=("site_id", "connectors_replaced", "connectors_due", "due_on"),
    unique_fields=("site_id", "due_on"),
)

CONTACT_RESISTANCE_SURVEY = declarations.chain(
    "engineering",
    name="contact_resistance_survey",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:resistance_uohm",
        "int:resistance_limit_uohm",
        "day:surveyed_on",
        "text:meter_ref",
    ),
    states=("booked", "reviewed", "closed"),
    readonly_fields=("site_id", "resistance_uohm"),
    summary_fields=("site_id", "resistance_uohm", "resistance_limit_uohm", "surveyed_on"),
    unique_fields=("site_id", "surveyed_on"),
)

CRIMP_QUALITY_CHECK = declarations.chain(
    "engineering",
    name="crimp_quality_check",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "int:crimps_tested",
        "int:crimps_failed",
        "day:checked_on",
        "text:lab_ref",
    ),
    states=("planned", "passed", "closed"),
    readonly_fields=("site_id", "crimps_tested"),
    summary_fields=("site_id", "crimps_tested", "crimps_failed", "checked_on"),
    unique_fields=("site_id", "checked_on"),
)

ENTITIES = (
    CONNECTOR_TORQUE_CHECK,
    MATING_AUDIT_RECORD,
    CONNECTOR_REPLACEMENT_BATCH,
    CONTACT_RESISTANCE_SURVEY,
    CRIMP_QUALITY_CHECK,
)
