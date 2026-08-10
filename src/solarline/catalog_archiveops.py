"""
Archive operations: Drawing registers, retention disposals and retrieval audits keep
records findable.
"""

from __future__ import annotations

from solarline import declarations

DRAWING_REGISTER_REVIEW = declarations.site_chain(
    "engineering",
    "drawing_register_review",
    ("int:drawings_checked", "int:drawings_stale", "day:reviewed_on", "text:reviewer"),
    ("draft", "accepted", "filed"),
)

RETENTION_DISPOSAL_RECORD = declarations.site_chain(
    "commercial",
    "retention_disposal_record",
    ("int:boxes_disposed", "int:boxes_due", "day:due_on", "cents:cost_cents"),
    ("scheduled", "completed", "closed"),
)

RETRIEVAL_AUDIT_RECORD = declarations.site_chain(
    "commercial",
    "retrieval_audit_record",
    ("int:retrievals_done", "int:retrievals_due", "day:due_on", "text:auditor"),
    ("open", "completed", "closed"),
)

SCAN_QUALITY_CHECK = declarations.site_chain(
    "engineering",
    "scan_quality_check",
    ("int:pages_checked", "int:pages_illegible", "day:checked_on", "text:inspector"),
    ("planned", "verified", "closed"),
)

HANDOVER_PACK_AUDIT = declarations.site_chain(
    "engineering",
    "handover_pack_audit",
    ("int:sections_checked", "int:sections_missing", "day:audited_on", "text:auditor"),
    ("booked", "reviewed", "closed"),
)

ENTITIES = (
    DRAWING_REGISTER_REVIEW,
    RETENTION_DISPOSAL_RECORD,
    RETRIEVAL_AUDIT_RECORD,
    SCAN_QUALITY_CHECK,
    HANDOVER_PACK_AUDIT,
)
