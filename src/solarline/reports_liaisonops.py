"""
Liaison operations book: Neighbour notices, community meetings and complaint handling
keep consent local.
"""

from __future__ import annotations

from solarline import store
from solarline.reports_common import Book, spec_book


def liaisonops_book(store: store.Store, as_of: str) -> Book:
    """Liaison operations position as of the stated day."""
    return spec_book(
        store,
        as_of,
        "notices_sent neighbour_notice_record sum:notices_sent completed",
        "meeting_attendees community_meeting_record sum:attendees completed",
        "complaint_cost_cents complaint_handling_record sum:cost_cents completed",
        "stakeholder_visits stakeholder_visit_record sum:visits_done completed",
        "consent_conditions_met consent_condition_review sum:conditions_met accepted",
    )
