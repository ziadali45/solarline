"""Archive operations book, checks and CLI assert outcomes."""

from solarline import reports, services_archiveops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_drawing_register_review,
    make_handover_pack_audit,
    make_retention_disposal_record,
    make_retrieval_audit_record,
    make_scan_quality_check,
)


def _seed_archiveops(engine: Engine) -> None:
    make_drawing_register_review(engine, "r10archiveops1")
    services_archiveops.accept_drawing_register_review(engine, "r10archiveops1", "boss")
    make_retention_disposal_record(engine, "r10archiveops2")
    services_archiveops.complete_retention_disposal_record(engine, "r10archiveops2", "boss")
    make_retrieval_audit_record(engine, "r10archiveops3")
    services_archiveops.complete_retrieval_audit_record(engine, "r10archiveops3", "boss")
    make_scan_quality_check(engine, "r10archiveops4")
    services_archiveops.verify_scan_quality_check(engine, "r10archiveops4", "boss")
    make_handover_pack_audit(engine, "r10archiveops5")
    services_archiveops.review_handover_pack_audit(engine, "r10archiveops5", "boss")


def test_archiveops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_archiveops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "archiveops", "2027-12-31")
    assert book["drawings_checked"] == 220
    assert book["boxes_disposed"] == 64
    assert book["retrievals_done"] == 31
    assert book["scan_pages_checked"] == 480
    assert book["pack_sections_checked"] == 58


def test_archiveops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_archiveops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "accepted_stale_drawings_over",
            "completed_disposal_short",
            "completed_retrieval_short",
            "verified_illegible_over",
            "reviewed_pack_sections_over",
        ),
    )
    store.execute(
        "UPDATE drawing_register_review SET drawings_stale = 300 WHERE id = 'r10archiveops1'"
    )
    assert "accepted_stale_drawings_over" in failing_checks(store)


def test_archiveops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(
        seeded_engine, make_drawing_register_review, "r10archiveops1", "drawing_register_review"
    )
    assert_duplicate(
        seeded_engine, make_retention_disposal_record, "r10archiveops2", "retention_disposal_record"
    )
    assert_duplicate(
        seeded_engine, make_retrieval_audit_record, "r10archiveops3", "retrieval_audit_record"
    )
    assert_duplicate(seeded_engine, make_scan_quality_check, "r10archiveops4", "scan_quality_check")
    assert_duplicate(
        seeded_engine, make_handover_pack_audit, "r10archiveops5", "handover_pack_audit"
    )


def test_archiveops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "archiveops",
        (
            "drawing_register_review",
            "retention_disposal_record",
            "retrieval_audit_record",
            "scan_quality_check",
            "handover_pack_audit",
        ),
        (
            "drawings_checked",
            "boxes_disposed",
            "retrievals_done",
            "scan_pages_checked",
            "pack_sections_checked",
        ),
    )
