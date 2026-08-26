"""
Heritage operations: Archaeology watching briefs, listed structure checks and finds
records keep heritage protected.
"""

from __future__ import annotations

from solarline import declarations

WATCHING_BRIEF_RECORD = declarations.site_chain(
    "engineering",
    "watching_brief_record",
    ("int:days_covered", "int:days_required", "day:due_on", "text:archaeologist"),
    ("scheduled", "completed", "closed"),
)

LISTED_STRUCTURE_CHECK = declarations.site_chain(
    "engineering",
    "listed_structure_check",
    ("int:structures_checked", "int:structures_damaged", "day:checked_on", "text:inspector"),
    ("planned", "verified", "closed"),
)

FINDS_PROCESSING_RECORD = declarations.site_chain(
    "commercial",
    "finds_processing_record",
    ("int:finds_processed", "int:finds_due", "day:due_on", "cents:cost_cents"),
    ("open", "completed", "closed"),
)

HERITAGE_CONDITION_SURVEY = declarations.site_chain(
    "engineering",
    "heritage_condition_survey",
    ("int:features_surveyed", "int:features_at_risk", "day:surveyed_on", "text:surveyor"),
    ("booked", "reviewed", "closed"),
)

EXCLUSION_ZONE_AUDIT = declarations.site_chain(
    "ops",
    "exclusion_zone_audit",
    ("int:zones_checked", "int:zones_breached", "day:audited_on", "text:auditor"),
    ("booked", "reviewed", "closed"),
)

ENTITIES = (
    WATCHING_BRIEF_RECORD,
    LISTED_STRUCTURE_CHECK,
    FINDS_PROCESSING_RECORD,
    HERITAGE_CONDITION_SURVEY,
    EXCLUSION_ZONE_AUDIT,
)
