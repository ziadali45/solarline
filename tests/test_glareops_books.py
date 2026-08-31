"""Glare operations book, checks and CLI assert outcomes."""

from solarline import reports, services_glareops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_aviation_glare_notice,
    make_glint_assessment_record,
    make_receptor_complaint_review,
    make_screening_fence_check,
    make_screening_planting_round,
)


def _seed_glareops(engine: Engine) -> None:
    make_glint_assessment_record(engine, "r10glareops1")
    services_glareops.review_glint_assessment_record(engine, "r10glareops1", "boss")
    make_screening_planting_round(engine, "r10glareops2")
    services_glareops.complete_screening_planting_round(engine, "r10glareops2", "boss")
    make_receptor_complaint_review(engine, "r10glareops3")
    services_glareops.complete_receptor_complaint_review(engine, "r10glareops3", "boss")
    make_screening_fence_check(engine, "r10glareops4")
    services_glareops.verify_screening_fence_check(engine, "r10glareops4", "boss")
    make_aviation_glare_notice(engine, "r10glareops5")
    services_glareops.complete_aviation_glare_notice(engine, "r10glareops5", "boss")


def test_glareops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_glareops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "glareops", "2027-12-31")
    assert book["glare_receptors_assessed"] == 26
    assert book["screening_plants_set"] == 480
    assert book["glare_complaints_reviewed"] == 7
    assert book["screening_panels_checked"] == 96
    assert book["aviation_notices_sent"] == 12


def test_glareops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_glareops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "reviewed_glare_over",
            "completed_screening_short",
            "completed_glare_complaint_short",
            "verified_screening_over",
            "completed_aviation_notice_short",
        ),
    )
    store.execute(
        "UPDATE glint_assessment_record SET receptors_affected = 40 WHERE id = 'r10glareops1'"
    )
    assert "reviewed_glare_over" in failing_checks(store)


def test_glareops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(
        seeded_engine, make_glint_assessment_record, "r10glareops1", "glint_assessment_record"
    )
    assert_duplicate(
        seeded_engine, make_screening_planting_round, "r10glareops2", "screening_planting_round"
    )
    assert_duplicate(
        seeded_engine, make_receptor_complaint_review, "r10glareops3", "receptor_complaint_review"
    )
    assert_duplicate(
        seeded_engine, make_screening_fence_check, "r10glareops4", "screening_fence_check"
    )
    assert_duplicate(
        seeded_engine, make_aviation_glare_notice, "r10glareops5", "aviation_glare_notice"
    )


def test_glareops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "glareops",
        (
            "glint_assessment_record",
            "screening_planting_round",
            "receptor_complaint_review",
            "screening_fence_check",
            "aviation_glare_notice",
        ),
        (
            "glare_receptors_assessed",
            "screening_plants_set",
            "glare_complaints_reviewed",
            "screening_panels_checked",
            "aviation_notices_sent",
        ),
    )
