"""
Heritage operations workflows: Archaeology watching briefs, listed structure checks and
finds records keep heritage protected.
"""

from __future__ import annotations

from solarline import workflow

complete_watching_brief_record = workflow.field_gate(
    "engineering.manage watching_brief_record scheduled completed days_covered < "
    "days_required watching_brief_short|days covered below days required"
)

verify_listed_structure_check = workflow.field_gate(
    "engineering.manage listed_structure_check planned verified "
    "structures_damaged > structures_checked damaged_structures_over|damaged "
    "structures above structures checked"
)

complete_finds_processing_record = workflow.field_gate(
    "commercial.manage finds_processing_record open completed finds_processed < "
    "finds_due finds_processing_short|finds processed below finds due"
)

review_heritage_condition_survey = workflow.field_gate(
    "engineering.manage heritage_condition_survey booked reviewed "
    "features_at_risk > features_surveyed heritage_features_over|at-risk "
    "features above features surveyed"
)

review_exclusion_zone_audit = workflow.field_gate(
    "ops.manage exclusion_zone_audit booked reviewed zones_breached > "
    "zones_checked breached_zones_over|breached zones above zones checked"
)
