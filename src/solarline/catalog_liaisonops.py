"""
Liaison operations: Neighbour notices, community meetings and complaint handling keep
consent local.
"""

from __future__ import annotations

from solarline import declarations

NEIGHBOUR_NOTICE_RECORD = declarations.site_chain(
    "commercial",
    "neighbour_notice_record",
    ("int:notices_sent", "int:notices_required", "day:due_on", "text:method"),
    ("scheduled", "completed", "closed"),
)

COMMUNITY_MEETING_RECORD = declarations.site_chain(
    "commercial",
    "community_meeting_record",
    ("int:attendees", "int:invited", "day:held_on", "text:chair"),
    ("scheduled", "completed", "closed"),
)

COMPLAINT_HANDLING_RECORD = declarations.site_chain(
    "commercial",
    "complaint_handling_record",
    ("int:complaints_closed", "int:complaints_due", "day:due_on", "cents:cost_cents"),
    ("open", "completed", "closed"),
)

STAKEHOLDER_VISIT_RECORD = declarations.site_chain(
    "commercial",
    "stakeholder_visit_record",
    ("int:visits_done", "int:visits_planned", "day:due_on", "text:host"),
    ("scheduled", "completed", "closed"),
)

CONSENT_CONDITION_REVIEW = declarations.site_chain(
    "engineering",
    "consent_condition_review",
    ("int:conditions_met", "int:conditions_total", "day:reviewed_on", "text:reviewer"),
    ("draft", "accepted", "filed"),
)

ENTITIES = (
    NEIGHBOUR_NOTICE_RECORD,
    COMMUNITY_MEETING_RECORD,
    COMPLAINT_HANDLING_RECORD,
    STAKEHOLDER_VISIT_RECORD,
    CONSENT_CONDITION_REVIEW,
)
