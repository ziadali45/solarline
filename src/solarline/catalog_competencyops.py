"""
Competency operations: Authorisations, refresher training and assessments keep crews
qualified.
"""

from __future__ import annotations

from solarline import declarations

AUTHORISATION_RENEWAL_RECORD = declarations.site_chain(
    "ops",
    "authorisation_renewal_record",
    ("int:renewals_done", "int:renewals_due", "day:due_on", "text:assessor"),
    ("scheduled", "completed", "closed"),
)

REFRESHER_TRAINING_BATCH = declarations.site_chain(
    "ops",
    "refresher_training_batch",
    ("int:staff_trained", "int:staff_due", "day:due_on", "cents:cost_cents"),
    ("scheduled", "completed", "closed"),
)

COMPETENCY_ASSESSMENT_RECORD = declarations.site_chain(
    "engineering",
    "competency_assessment_record",
    ("int:assessed", "int:passed", "day:assessed_on", "text:assessor"),
    ("booked", "reviewed", "closed"),
)

PERMIT_HOLDER_AUDIT = declarations.site_chain(
    "ops",
    "permit_holder_audit",
    ("int:holders_checked", "int:holders_expired", "day:audited_on", "text:auditor"),
    ("booked", "reviewed", "closed"),
)

INDUCTION_COMPLETION_RECORD = declarations.site_chain(
    "ops",
    "induction_completion_record",
    ("int:inductions_done", "int:inductions_due", "day:due_on", "text:trainer"),
    ("scheduled", "completed", "closed"),
)

ENTITIES = (
    AUTHORISATION_RENEWAL_RECORD,
    REFRESHER_TRAINING_BATCH,
    COMPETENCY_ASSESSMENT_RECORD,
    PERMIT_HOLDER_AUDIT,
    INDUCTION_COMPLETION_RECORD,
)
