"""Privacy operations book, checks and CLI assert outcomes."""

from solarline import reports, services_privacyops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_access_audit_record,
    make_breach_drill_record,
    make_consent_record_audit,
    make_data_subject_request,
    make_retention_review_record,
)


def _seed_privacyops(engine: Engine) -> None:
    make_data_subject_request(engine, "r10privacyops1")
    services_privacyops.complete_data_subject_request(engine, "r10privacyops1", "boss")
    make_retention_review_record(engine, "r10privacyops2")
    services_privacyops.accept_retention_review_record(engine, "r10privacyops2", "boss")
    make_access_audit_record(engine, "r10privacyops3")
    services_privacyops.review_access_audit_record(engine, "r10privacyops3", "boss")
    make_consent_record_audit(engine, "r10privacyops4")
    services_privacyops.review_consent_record_audit(engine, "r10privacyops4", "boss")
    make_breach_drill_record(engine, "r10privacyops5")
    services_privacyops.complete_breach_drill_record(engine, "r10privacyops5", "boss")


def test_privacyops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_privacyops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "privacyops", "2027-12-31")
    assert book["subject_requests_done"] == 3
    assert book["retention_records_reviewed"] == 420
    assert book["accounts_checked"] == 86
    assert book["consents_checked"] == 240
    assert book["breach_drill_cost_cents"] == 330000


def test_privacyops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_privacyops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "completed_subject_request_short",
            "accepted_retention_short",
            "reviewed_stale_accounts_over",
            "reviewed_missing_consents_over",
            "completed_breach_drill_short",
        ),
    )
    store.execute("UPDATE data_subject_request SET requests_done = 1 WHERE id = 'r10privacyops1'")
    assert "completed_subject_request_short" in failing_checks(store)


def test_privacyops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(
        seeded_engine, make_data_subject_request, "r10privacyops1", "data_subject_request"
    )
    assert_duplicate(
        seeded_engine, make_retention_review_record, "r10privacyops2", "retention_review_record"
    )
    assert_duplicate(
        seeded_engine, make_access_audit_record, "r10privacyops3", "access_audit_record"
    )
    assert_duplicate(
        seeded_engine, make_consent_record_audit, "r10privacyops4", "consent_record_audit"
    )
    assert_duplicate(
        seeded_engine, make_breach_drill_record, "r10privacyops5", "breach_drill_record"
    )


def test_privacyops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "privacyops",
        (
            "data_subject_request",
            "retention_review_record",
            "access_audit_record",
            "consent_record_audit",
            "breach_drill_record",
        ),
        (
            "subject_requests_done",
            "retention_records_reviewed",
            "accounts_checked",
            "consents_checked",
            "breach_drill_cost_cents",
        ),
    )
