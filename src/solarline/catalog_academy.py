"""
Training academy: Competency is assessed, apprentices progress, certifications renew and
drills are practised before they are needed.
"""

from __future__ import annotations

from solarline import declarations

COMPETENCY_ASSESSMENT = declarations.chain(
    "ops",
    name="competency_assessment",
    fields=(
        declarations.ref("staff_id", "staff"),
        declarations.text("skill"),
        declarations.day("assessed_on"),
        declarations.integer("score_bp", minimum=0),
        declarations.integer("pass_bp", minimum=0),
    ),
    states=("booked", "assessed", "passed", "failed"),
    readonly_fields=("staff_id", "skill"),
    summary_fields=("staff_id", "skill", "assessed_on", "score_bp"),
    unique_fields=("staff_id", "skill", "assessed_on"),
)

APPRENTICESHIP_RECORD = declarations.chain(
    "ops",
    name="apprenticeship_record",
    fields=(
        declarations.ref("staff_id", "staff"),
        declarations.text("programme"),
        declarations.day("started_on"),
        declarations.integer("hours_logged", minimum=0),
        declarations.integer("hours_required", minimum=0),
    ),
    states=("enrolled", "in_progress", "completed", "withdrawn"),
    readonly_fields=("staff_id", "programme"),
    summary_fields=("staff_id", "programme", "started_on", "hours_logged"),
    unique_fields=("staff_id", "programme"),
)

CERTIFICATION_RENEWAL = declarations.chain(
    "ops",
    name="certification_renewal",
    fields=(
        declarations.ref("staff_id", "staff"),
        declarations.text("certification"),
        declarations.day("expires_on"),
        declarations.day("renewed_on"),
        declarations.day("new_expires_on"),
    ),
    states=("due", "renewed", "lapsed"),
    readonly_fields=("staff_id", "certification"),
    summary_fields=("staff_id", "certification", "expires_on", "renewed_on"),
    unique_fields=("staff_id", "certification", "expires_on"),
)

SAFETY_DRILL = declarations.chain(
    "ops",
    name="safety_drill",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.day("drilled_on"),
        declarations.enum("kind", ("fire", "rescue", "spill", "medical")),
        declarations.integer("participants", minimum=0),
        declarations.integer("evacuation_seconds", minimum=0),
        declarations.integer("limit_seconds", minimum=0),
    ),
    states=("planned", "performed", "closed"),
    readonly_fields=("site_id", "drilled_on"),
    summary_fields=("site_id", "drilled_on", "kind", "participants"),
    unique_fields=("site_id", "drilled_on", "kind"),
)

ENTITIES = (COMPETENCY_ASSESSMENT, APPRENTICESHIP_RECORD, CERTIFICATION_RENEWAL, SAFETY_DRILL)
