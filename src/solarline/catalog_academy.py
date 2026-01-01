"""
Training academy: Competency is assessed, apprentices progress, certifications renew and
drills are practised before they are needed.
"""

from __future__ import annotations

from solarline import declarations

COMPETENCY_ASSESSMENT = declarations.chain(
    "ops",
    name="competency_assessment",
    fields=declarations.field_spec(
        "ref:staff_id:staff", "text:skill", "day:assessed_on", "int:score_bp", "int:pass_bp"
    ),
    states=("booked", "assessed", "passed", "failed"),
    readonly_fields=("staff_id", "skill"),
    summary_fields=("staff_id", "skill", "assessed_on", "score_bp"),
    unique_fields=("staff_id", "skill", "assessed_on"),
)

APPRENTICESHIP_RECORD = declarations.chain(
    "ops",
    name="apprenticeship_record",
    fields=declarations.field_spec(
        "ref:staff_id:staff",
        "text:programme",
        "day:started_on",
        "int:hours_logged",
        "int:hours_required",
    ),
    states=("enrolled", "in_progress", "completed", "withdrawn"),
    readonly_fields=("staff_id", "programme"),
    summary_fields=("staff_id", "programme", "started_on", "hours_logged"),
    unique_fields=("staff_id", "programme"),
)

CERTIFICATION_RENEWAL = declarations.chain(
    "ops",
    name="certification_renewal",
    fields=declarations.field_spec(
        "ref:staff_id:staff",
        "text:certification",
        "day:expires_on",
        "day:renewed_on",
        "day:new_expires_on",
    ),
    states=("due", "renewed", "lapsed"),
    readonly_fields=("staff_id", "certification"),
    summary_fields=("staff_id", "certification", "expires_on", "renewed_on"),
    unique_fields=("staff_id", "certification", "expires_on"),
)

SAFETY_DRILL = declarations.chain(
    "ops",
    name="safety_drill",
    fields=declarations.field_spec(
        "ref:site_id:site",
        "day:drilled_on",
        "enum:kind:fire|rescue|spill|medical",
        "int:participants",
        "int:evacuation_seconds",
        "int:limit_seconds",
    ),
    states=("planned", "performed", "closed"),
    readonly_fields=("site_id", "drilled_on"),
    summary_fields=("site_id", "drilled_on", "kind", "participants"),
    unique_fields=("site_id", "drilled_on", "kind"),
)

ENTITIES = (COMPETENCY_ASSESSMENT, APPRENTICESHIP_RECORD, CERTIFICATION_RENEWAL, SAFETY_DRILL)
