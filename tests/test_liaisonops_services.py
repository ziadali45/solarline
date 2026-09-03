"""Liaison operations workflow gates assert outcomes."""

from solarline import services_liaisonops
from solarline.engine import Engine
from tests import conftest as _conftest
from tests.conftest import assert_refusal

make_neighbour_notice_record = _conftest.make_neighbour_notice_record
make_community_meeting_record = _conftest.make_community_meeting_record
make_complaint_handling_record = _conftest.make_complaint_handling_record
make_stakeholder_visit_record = _conftest.make_stakeholder_visit_record
make_consent_condition_review = _conftest.make_consent_condition_review


def test_complete_neighbour_notice_record_gate(seeded_engine: Engine) -> None:
    make_neighbour_notice_record(seeded_engine, "r10liaisonops1bad", notices_sent="34")
    with assert_refusal("neighbour_notice_short"):
        services_liaisonops.complete_neighbour_notice_record(
            seeded_engine, "r10liaisonops1bad", "boss"
        )
    make_neighbour_notice_record(seeded_engine, "r10liaisonops1", due_on="2028-01-28")
    done = services_liaisonops.complete_neighbour_notice_record(
        seeded_engine, "r10liaisonops1", "boss"
    )
    assert done["state"] == "completed"


def test_complete_community_meeting_record_gate(seeded_engine: Engine) -> None:
    make_community_meeting_record(seeded_engine, "r10liaisonops2bad", attendees="160")
    with assert_refusal("attendees_over_invited"):
        services_liaisonops.complete_community_meeting_record(
            seeded_engine, "r10liaisonops2bad", "boss"
        )
    make_community_meeting_record(seeded_engine, "r10liaisonops2", held_on="2028-01-12")
    done = services_liaisonops.complete_community_meeting_record(
        seeded_engine, "r10liaisonops2", "boss"
    )
    assert done["state"] == "completed"


def test_complete_complaint_handling_record_gate(seeded_engine: Engine) -> None:
    make_complaint_handling_record(seeded_engine, "r10liaisonops3bad", complaints_closed="4")
    with assert_refusal("complaint_closure_short"):
        services_liaisonops.complete_complaint_handling_record(
            seeded_engine, "r10liaisonops3bad", "boss"
        )
    make_complaint_handling_record(seeded_engine, "r10liaisonops3", due_on="2028-01-29")
    done = services_liaisonops.complete_complaint_handling_record(
        seeded_engine, "r10liaisonops3", "boss"
    )
    assert done["state"] == "completed"


def test_complete_stakeholder_visit_record_gate(seeded_engine: Engine) -> None:
    make_stakeholder_visit_record(seeded_engine, "r10liaisonops4bad", visits_done="3")
    with assert_refusal("stakeholder_visit_short"):
        services_liaisonops.complete_stakeholder_visit_record(
            seeded_engine, "r10liaisonops4bad", "boss"
        )
    make_stakeholder_visit_record(seeded_engine, "r10liaisonops4", due_on="2028-01-30")
    done = services_liaisonops.complete_stakeholder_visit_record(
        seeded_engine, "r10liaisonops4", "boss"
    )
    assert done["state"] == "completed"


def test_accept_consent_condition_review_gate(seeded_engine: Engine) -> None:
    make_consent_condition_review(seeded_engine, "r10liaisonops5bad", conditions_met="8")
    with assert_refusal("consent_conditions_short"):
        services_liaisonops.accept_consent_condition_review(
            seeded_engine, "r10liaisonops5bad", "boss"
        )
    make_consent_condition_review(seeded_engine, "r10liaisonops5", reviewed_on="2028-01-14")
    done = services_liaisonops.accept_consent_condition_review(
        seeded_engine, "r10liaisonops5", "boss"
    )
    assert done["state"] == "accepted"
