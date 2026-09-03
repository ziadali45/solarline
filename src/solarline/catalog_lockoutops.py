"""
Lockout operations: Lockout audits, tag checks and isolation verifications keep work de-
energised.
"""

from __future__ import annotations

from solarline import declarations

LOCKOUT_AUDIT_RECORD = declarations.site_chain(
    "engineering",
    "lockout_audit_record",
    ("int:locks_checked", "int:locks_missing", "day:audited_on", "text:auditor"),
    ("booked", "reviewed", "closed"),
)

ISOLATION_VERIFICATION = declarations.site_chain(
    "engineering",
    "isolation_verification",
    ("int:points_verified", "int:points_required", "day:verified_on", "text:verifier"),
    ("draft", "accepted", "filed"),
)

TAG_STATION_CHECK = declarations.site_chain(
    "ops",
    "tag_station_check",
    ("int:stations_stocked", "int:stations_total", "day:checked_on", "text:inspector"),
    ("planned", "verified", "closed"),
)

HASP_REPLACEMENT_BATCH = declarations.site_chain(
    "ops",
    "hasp_replacement_batch",
    ("int:hasps_replaced", "int:hasps_due", "day:due_on", "cents:cost_cents"),
    ("open", "completed", "closed"),
)

STORED_ENERGY_REVIEW = declarations.site_chain(
    "engineering",
    "stored_energy_review",
    ("int:sources_checked", "int:sources_live", "day:reviewed_on", "text:reviewer"),
    ("draft", "accepted", "filed"),
)

ENTITIES = (
    LOCKOUT_AUDIT_RECORD,
    ISOLATION_VERIFICATION,
    TAG_STATION_CHECK,
    HASP_REPLACEMENT_BATCH,
    STORED_ENERGY_REVIEW,
)
