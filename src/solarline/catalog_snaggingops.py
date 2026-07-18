"""
Snagging operations: Snag lists, defect closures and handover walks keep completion
honest.
"""

from __future__ import annotations

from solarline import declarations

SNAG_LIST_RECORD = declarations.site_chain(
    "engineering",
    "snag_list_record",
    ("int:snags_open", "int:snags_total", "day:listed_on", "text:inspector"),
    ("draft", "accepted", "filed"),
)

DEFECT_CLOSURE_BATCH = declarations.site_chain(
    "ops",
    "defect_closure_batch",
    ("int:defects_closed", "int:defects_due", "day:due_on", "cents:cost_cents"),
    ("open", "completed", "closed"),
)

HANDOVER_WALK_RECORD = declarations.site_chain(
    "engineering",
    "handover_walk_record",
    ("int:areas_walked", "int:areas_total", "day:walked_on", "text:lead"),
    ("scheduled", "completed", "closed"),
)

PUNCH_ITEM_REVIEW = declarations.site_chain(
    "engineering",
    "punch_item_review",
    ("int:items_reviewed", "int:items_total", "day:reviewed_on", "text:reviewer"),
    ("draft", "accepted", "filed"),
)

COMPLETION_CERTIFICATE_CHECK = declarations.site_chain(
    "commercial",
    "completion_certificate_check",
    ("int:conditions_met", "int:conditions_total", "day:due_on", "cents:retention_cents"),
    ("open", "verified", "closed"),
)

ENTITIES = (
    SNAG_LIST_RECORD,
    DEFECT_CLOSURE_BATCH,
    HANDOVER_WALK_RECORD,
    PUNCH_ITEM_REVIEW,
    COMPLETION_CERTIFICATE_CHECK,
)
