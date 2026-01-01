"""Customer care book, checks and CLI assert outcomes."""

from solarline import reports, services_care
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_complaint_case,
    make_escalation_record,
    make_satisfaction_survey,
    make_service_credit_note,
)


def _seed_care(engine: Engine) -> None:
    make_complaint_case(engine, "r8care1")
    engine.transition("complaint_case", "r8care1", "investigating", "boss")
    services_care.resolve_complaint(engine, "r8care1", "boss")
    make_satisfaction_survey(engine, "r8care2")
    engine.transition("satisfaction_survey", "r8care2", "answered", "boss")
    services_care.report_satisfaction(engine, "r8care2", "boss")
    make_escalation_record(engine, "r8care3")
    engine.transition("escalation_record", "r8care3", "in_progress", "boss")
    services_care.close_escalation(engine, "r8care3", "boss")
    make_service_credit_note(engine, "r8care4")
    services_care.issue_service_credit(engine, "r8care4", "boss")


def test_care_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_care(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "care", "2027-12-31")
    assert book["complaints_open"] == 0
    assert book["satisfaction_score_total"] == 9
    assert book["escalations_open"] == 0
    assert book["service_credit_cents"] == 25000


def test_care_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_care(seeded_engine)
    assert_checks_clean(
        store,
        (
            "resolved_complaint_dates_unordered",
            "reported_satisfaction_implausible",
            "closed_escalation_level_invalid",
            "issued_credit_over_invoice",
        ),
    )
    store.execute("UPDATE complaint_case SET due_on = 2027-01-01 WHERE id = 'r8care1'")
    assert "resolved_complaint_dates_unordered" in failing_checks(store)


def test_care_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(seeded_engine, make_complaint_case, "r8care1", "complaint_case")
    assert_duplicate(seeded_engine, make_satisfaction_survey, "r8care2", "satisfaction_survey")
    assert_duplicate(seeded_engine, make_escalation_record, "r8care3", "escalation_record")
    assert_duplicate(seeded_engine, make_service_credit_note, "r8care4", "service_credit_note")


def test_care_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "care",
        ("complaint_case", "satisfaction_survey", "escalation_record", "service_credit_note"),
        ("complaints_open", "satisfaction_score_total", "escalations_open", "service_credit_cents"),
    )
