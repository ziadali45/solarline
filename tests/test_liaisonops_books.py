"""Liaison operations book, checks and CLI assert outcomes."""

from solarline import reports, services_liaisonops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_community_meeting_record,
    make_complaint_handling_record,
    make_consent_condition_review,
    make_neighbour_notice_record,
    make_stakeholder_visit_record,
)


def _seed_liaisonops(engine: Engine) -> None:
    make_neighbour_notice_record(engine, "r10liaisonops1")
    services_liaisonops.complete_neighbour_notice_record(engine, "r10liaisonops1", "boss")
    make_community_meeting_record(engine, "r10liaisonops2")
    services_liaisonops.complete_community_meeting_record(engine, "r10liaisonops2", "boss")
    make_complaint_handling_record(engine, "r10liaisonops3")
    services_liaisonops.complete_complaint_handling_record(engine, "r10liaisonops3", "boss")
    make_stakeholder_visit_record(engine, "r10liaisonops4")
    services_liaisonops.complete_stakeholder_visit_record(engine, "r10liaisonops4", "boss")
    make_consent_condition_review(engine, "r10liaisonops5")
    services_liaisonops.accept_consent_condition_review(engine, "r10liaisonops5", "boss")


def test_liaisonops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_liaisonops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "liaisonops", "2027-12-31")
    assert book["notices_sent"] == 86
    assert book["meeting_attendees"] == 42
    assert book["complaint_cost_cents"] == 170000
    assert book["stakeholder_visits"] == 8
    assert book["consent_conditions_met"] == 17


def test_liaisonops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_liaisonops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "completed_notice_short",
            "completed_attendees_over",
            "completed_complaint_short",
            "completed_visit_short",
            "accepted_consent_short",
        ),
    )
    store.execute(
        "UPDATE neighbour_notice_record SET notices_sent = 34 WHERE id = 'r10liaisonops1'"
    )
    assert "completed_notice_short" in failing_checks(store)


def test_liaisonops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(
        seeded_engine, make_neighbour_notice_record, "r10liaisonops1", "neighbour_notice_record"
    )
    assert_duplicate(
        seeded_engine, make_community_meeting_record, "r10liaisonops2", "community_meeting_record"
    )
    assert_duplicate(
        seeded_engine, make_complaint_handling_record, "r10liaisonops3", "complaint_handling_record"
    )
    assert_duplicate(
        seeded_engine, make_stakeholder_visit_record, "r10liaisonops4", "stakeholder_visit_record"
    )
    assert_duplicate(
        seeded_engine, make_consent_condition_review, "r10liaisonops5", "consent_condition_review"
    )


def test_liaisonops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "liaisonops",
        (
            "neighbour_notice_record",
            "community_meeting_record",
            "complaint_handling_record",
            "stakeholder_visit_record",
            "consent_condition_review",
        ),
        (
            "notices_sent",
            "meeting_attendees",
            "complaint_cost_cents",
            "stakeholder_visits",
            "consent_conditions_met",
        ),
    )
