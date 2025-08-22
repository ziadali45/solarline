"""
Training academy workflows: Competency is assessed, apprentices progress, certifications
renew and drills are practised before they are needed.
"""

from __future__ import annotations

from solarline import workflow

pass_competency = workflow.gate(
    "ops.manage",
    "competency_assessment",
    "assessed",
    "passed",
    lambda row: int(row["score_bp"]) < int(row["pass_bp"]),
    "competency_below_pass",
    "score below pass mark",
)

complete_apprenticeship = workflow.gate(
    "ops.manage",
    "apprenticeship_record",
    "in_progress",
    "completed",
    lambda row: int(row["hours_logged"]) < int(row["hours_required"]),
    "apprenticeship_hours_short",
    "logged hours below programme requirement",
)

renew_certification = workflow.gate(
    "ops.manage",
    "certification_renewal",
    "due",
    "renewed",
    lambda row: str(row["new_expires_on"]) <= str(row["expires_on"]),
    "certification_not_extended",
    "renewal does not extend expiry",
)

close_safety_drill = workflow.gate(
    "ops.manage",
    "safety_drill",
    "performed",
    "closed",
    lambda row: (
        int(row["evacuation_seconds"]) > int(row["limit_seconds"]) or int(row["participants"]) <= 0
    ),
    "drill_over_limit",
    "evacuation over limit or nobody drilled",
)
