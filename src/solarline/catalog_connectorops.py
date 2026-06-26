"""
Connector operations: Connector torque checks, mating audits and replacement batches
keep joints cool.
"""

from __future__ import annotations

from solarline import declarations

CONNECTOR_TORQUE_CHECK = declarations.site_chain(
    "ops",
    "connector_torque_check",
    ("int:connectors_checked", "int:connectors_loose", "day:checked_on", "text:inspector"),
    ("planned", "passed", "closed"),
)

MATING_AUDIT_RECORD = declarations.site_chain(
    "engineering",
    "mating_audit_record",
    ("int:pairs_audited", "int:pairs_mismatched", "day:audited_on", "text:audit_ref"),
    ("booked", "reviewed", "closed"),
)

CONNECTOR_REPLACEMENT_BATCH = declarations.site_chain(
    "ops",
    "connector_replacement_batch",
    ("int:connectors_replaced", "int:connectors_due", "day:due_on", "cents:cost_cents"),
    ("open", "completed", "closed"),
)

CONTACT_RESISTANCE_SURVEY = declarations.site_chain(
    "engineering",
    "contact_resistance_survey",
    ("int:resistance_uohm", "int:resistance_limit_uohm", "day:surveyed_on", "text:meter_ref"),
    ("booked", "reviewed", "closed"),
)

CRIMP_QUALITY_CHECK = declarations.site_chain(
    "engineering",
    "crimp_quality_check",
    ("int:crimps_tested", "int:crimps_failed", "day:checked_on", "text:lab_ref"),
    ("planned", "passed", "closed"),
)

ENTITIES = (
    CONNECTOR_TORQUE_CHECK,
    MATING_AUDIT_RECORD,
    CONNECTOR_REPLACEMENT_BATCH,
    CONTACT_RESISTANCE_SURVEY,
    CRIMP_QUALITY_CHECK,
)
