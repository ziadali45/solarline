"""
Liaison operations workflows: Neighbour notices, community meetings and complaint
handling keep consent local.
"""

from __future__ import annotations

from solarline import workflow

complete_neighbour_notice_record = workflow.field_gate(
    "commercial.manage neighbour_notice_record scheduled completed notices_sent "
    "< notices_required neighbour_notice_short|notices sent below notices "
    "required"
)

complete_community_meeting_record = workflow.field_gate(
    "commercial.manage community_meeting_record scheduled completed attendees > "
    "invited attendees_over_invited|attendees above invited count"
)

complete_complaint_handling_record = workflow.field_gate(
    "commercial.manage complaint_handling_record open completed "
    "complaints_closed < complaints_due complaint_closure_short|complaints "
    "closed below complaints due"
)

complete_stakeholder_visit_record = workflow.field_gate(
    "commercial.manage stakeholder_visit_record scheduled completed visits_done "
    "< visits_planned stakeholder_visit_short|visits done below visits planned"
)

accept_consent_condition_review = workflow.field_gate(
    "engineering.manage consent_condition_review draft accepted conditions_met < "
    "conditions_total consent_conditions_short|conditions met below conditions "
    "total"
)
