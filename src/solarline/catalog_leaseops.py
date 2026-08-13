"""
Lease operations: Lease obligations, boundary inspections and rent reviews keep land
rights clean.
"""

from __future__ import annotations

from solarline import declarations

LEASE_OBLIGATION_REVIEW = declarations.site_chain(
    "commercial",
    "lease_obligation_review",
    ("int:obligations_met", "int:obligations_total", "day:reviewed_on", "text:reviewer"),
    ("draft", "accepted", "filed"),
)

BOUNDARY_INSPECTION_RECORD = declarations.site_chain(
    "ops",
    "boundary_inspection_record",
    ("int:markers_checked", "int:markers_missing", "day:inspected_on", "text:inspector"),
    ("planned", "verified", "closed"),
)

RENT_REVIEW_RECORD = declarations.site_chain(
    "finance",
    "rent_review_record",
    ("cents:rent_agreed_cents", "cents:rent_due_cents", "day:due_on", "text:agent_ref"),
    ("open", "settled", "closed"),
)

WAYLEAVE_AUDIT_RECORD = declarations.site_chain(
    "commercial",
    "wayleave_audit_record",
    ("int:agreements_checked", "int:agreements_expired", "day:audited_on", "text:auditor"),
    ("booked", "reviewed", "closed"),
)

LAND_RESTORATION_CHECK = declarations.site_chain(
    "engineering",
    "land_restoration_check",
    ("int:hectares_restored", "int:hectares_due", "day:due_on", "cents:cost_cents"),
    ("scheduled", "completed", "closed"),
)

ENTITIES = (
    LEASE_OBLIGATION_REVIEW,
    BOUNDARY_INSPECTION_RECORD,
    RENT_REVIEW_RECORD,
    WAYLEAVE_AUDIT_RECORD,
    LAND_RESTORATION_CHECK,
)
