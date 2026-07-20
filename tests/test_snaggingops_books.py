"""Snagging operations book, checks and CLI assert outcomes."""

from solarline import reports, services_snaggingops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_completion_certificate_check,
    make_defect_closure_batch,
    make_handover_walk_record,
    make_punch_item_review,
    make_snag_list_record,
)


def _seed_snaggingops(engine: Engine) -> None:
    make_snag_list_record(engine, "r10snaggingops1")
    services_snaggingops.accept_snag_list_record(engine, "r10snaggingops1", "boss")
    make_defect_closure_batch(engine, "r10snaggingops2")
    services_snaggingops.complete_defect_closure_batch(engine, "r10snaggingops2", "boss")
    make_handover_walk_record(engine, "r10snaggingops3")
    services_snaggingops.complete_handover_walk_record(engine, "r10snaggingops3", "boss")
    make_punch_item_review(engine, "r10snaggingops4")
    services_snaggingops.accept_punch_item_review(engine, "r10snaggingops4", "boss")
    make_completion_certificate_check(engine, "r10snaggingops5")
    services_snaggingops.verify_completion_certificate_check(engine, "r10snaggingops5", "boss")


def test_snaggingops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_snaggingops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "snaggingops", "2027-12-31")
    assert book["snags_open"] == 14
    assert book["defect_cost_cents"] == 490000
    assert book["handover_areas_walked"] == 12
    assert book["punch_items_reviewed"] == 74
    assert book["retention_cents"] == 2500000


def test_snaggingops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_snaggingops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "accepted_open_snags_over",
            "completed_defect_short",
            "completed_handover_short",
            "accepted_punch_review_short",
            "verified_completion_short",
        ),
    )
    store.execute("UPDATE snag_list_record SET snags_open = 140 WHERE id = 'r10snaggingops1'")
    assert "accepted_open_snags_over" in failing_checks(store)


def test_snaggingops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(seeded_engine, make_snag_list_record, "r10snaggingops1", "snag_list_record")
    assert_duplicate(
        seeded_engine, make_defect_closure_batch, "r10snaggingops2", "defect_closure_batch"
    )
    assert_duplicate(
        seeded_engine, make_handover_walk_record, "r10snaggingops3", "handover_walk_record"
    )
    assert_duplicate(seeded_engine, make_punch_item_review, "r10snaggingops4", "punch_item_review")
    assert_duplicate(
        seeded_engine,
        make_completion_certificate_check,
        "r10snaggingops5",
        "completion_certificate_check",
    )


def test_snaggingops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "snaggingops",
        (
            "snag_list_record",
            "defect_closure_batch",
            "handover_walk_record",
            "punch_item_review",
            "completion_certificate_check",
        ),
        (
            "snags_open",
            "defect_cost_cents",
            "handover_areas_walked",
            "punch_items_reviewed",
            "retention_cents",
        ),
    )
