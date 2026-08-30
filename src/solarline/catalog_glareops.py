"""
Glare operations: Glint assessments, receptor checks and screening maintenance keep
reflections managed.
"""

from __future__ import annotations

from solarline import declarations

GLINT_ASSESSMENT_RECORD = declarations.site_chain(
    "engineering",
    "glint_assessment_record",
    ("int:receptors_assessed", "int:receptors_affected", "day:assessed_on", "text:consultant"),
    ("booked", "reviewed", "closed"),
)

SCREENING_PLANTING_ROUND = declarations.site_chain(
    "ops",
    "screening_planting_round",
    ("int:plants_set", "int:plants_due", "day:due_on", "cents:cost_cents"),
    ("scheduled", "completed", "closed"),
)

RECEPTOR_COMPLAINT_REVIEW = declarations.site_chain(
    "commercial",
    "receptor_complaint_review",
    ("int:complaints_reviewed", "int:complaints_due", "day:due_on", "text:handler"),
    ("open", "completed", "closed"),
)

SCREENING_FENCE_CHECK = declarations.site_chain(
    "ops",
    "screening_fence_check",
    ("int:panels_checked", "int:panels_damaged", "day:checked_on", "text:inspector"),
    ("planned", "verified", "closed"),
)

AVIATION_GLARE_NOTICE = declarations.site_chain(
    "commercial",
    "aviation_glare_notice",
    ("int:notices_sent", "int:notices_required", "day:due_on", "text:method"),
    ("scheduled", "completed", "closed"),
)

ENTITIES = (
    GLINT_ASSESSMENT_RECORD,
    SCREENING_PLANTING_ROUND,
    RECEPTOR_COMPLAINT_REVIEW,
    SCREENING_FENCE_CHECK,
    AVIATION_GLARE_NOTICE,
)
