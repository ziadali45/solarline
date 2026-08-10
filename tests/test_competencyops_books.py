"""Competency operations book, checks and CLI assert outcomes."""

from solarline import reports, services_competencyops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_authorisation_renewal_record,
    make_competency_assessment_record,
    make_induction_completion_record,
    make_permit_holder_audit,
    make_refresher_training_batch,
)


def _seed_competencyops(engine: Engine) -> None:
    make_authorisation_renewal_record(engine, "r10competencyops1")
    services_competencyops.complete_authorisation_renewal_record(
        engine, "r10competencyops1", "boss"
    )
    make_refresher_training_batch(engine, "r10competencyops2")
    services_competencyops.complete_refresher_training_batch(engine, "r10competencyops2", "boss")
    make_competency_assessment_record(engine, "r10competencyops3")
    services_competencyops.review_competency_assessment_record(engine, "r10competencyops3", "boss")
    make_permit_holder_audit(engine, "r10competencyops4")
    services_competencyops.review_permit_holder_audit(engine, "r10competencyops4", "boss")
    make_induction_completion_record(engine, "r10competencyops5")
    services_competencyops.complete_induction_completion_record(engine, "r10competencyops5", "boss")


def test_competencyops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_competencyops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "competencyops", "2027-12-31")
    assert book["authorisation_renewals"] == 18
    assert book["refresher_staff_trained"] == 42
    assert book["competency_assessed"] == 24
    assert book["permit_holders_checked"] == 36
    assert book["inductions_done"] == 27


def test_competencyops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_competencyops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "completed_renewal_short",
            "completed_refresher_short",
            "reviewed_passed_over",
            "reviewed_expired_over",
            "completed_induction_short",
        ),
    )
    store.execute(
        "UPDATE authorisation_renewal_record SET renewals_done = 7 WHERE id = 'r10competencyops1'"
    )
    assert "completed_renewal_short" in failing_checks(store)


def test_competencyops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(
        seeded_engine,
        make_authorisation_renewal_record,
        "r10competencyops1",
        "authorisation_renewal_record",
    )
    assert_duplicate(
        seeded_engine,
        make_refresher_training_batch,
        "r10competencyops2",
        "refresher_training_batch",
    )
    assert_duplicate(
        seeded_engine,
        make_competency_assessment_record,
        "r10competencyops3",
        "competency_assessment_record",
    )
    assert_duplicate(
        seeded_engine, make_permit_holder_audit, "r10competencyops4", "permit_holder_audit"
    )
    assert_duplicate(
        seeded_engine,
        make_induction_completion_record,
        "r10competencyops5",
        "induction_completion_record",
    )


def test_competencyops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "competencyops",
        (
            "authorisation_renewal_record",
            "refresher_training_batch",
            "competency_assessment_record",
            "permit_holder_audit",
            "induction_completion_record",
        ),
        (
            "authorisation_renewals",
            "refresher_staff_trained",
            "competency_assessed",
            "permit_holders_checked",
            "inductions_done",
        ),
    )
