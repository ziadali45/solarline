"""Fencing operations book, checks and CLI assert outcomes."""

from solarline import reports, services_fencingops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_barbed_wire_check,
    make_fence_line_inspection,
    make_mesh_repair_batch,
    make_post_replacement_record,
    make_signage_audit_record,
)


def _seed_fencingops(engine: Engine) -> None:
    make_fence_line_inspection(engine, "r10fencingops1")
    services_fencingops.pass_fence_line_inspection(engine, "r10fencingops1", "boss")
    make_mesh_repair_batch(engine, "r10fencingops2")
    services_fencingops.complete_mesh_repair_batch(engine, "r10fencingops2", "boss")
    make_post_replacement_record(engine, "r10fencingops3")
    services_fencingops.complete_post_replacement_record(engine, "r10fencingops3", "boss")
    make_signage_audit_record(engine, "r10fencingops4")
    services_fencingops.review_signage_audit_record(engine, "r10fencingops4", "boss")
    make_barbed_wire_check(engine, "r10fencingops5")
    services_fencingops.pass_barbed_wire_check(engine, "r10fencingops5", "boss")


def test_fencingops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_fencingops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "fencingops", "2027-12-31")
    assert book["fence_metres_checked"] == 2400
    assert book["mesh_cost_cents"] == 380000
    assert book["fence_post_cost_cents"] == 440000
    assert book["signs_present"] == 72
    assert book["wire_spans_checked"] == 190


def test_fencingops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_fencingops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "passed_fence_damage_over",
            "completed_mesh_short",
            "completed_fence_post_short",
            "reviewed_signage_missing",
            "passed_broken_spans_over",
        ),
    )
    store.execute(
        "UPDATE fence_line_inspection SET metres_damaged = 3100 WHERE id = 'r10fencingops1'"
    )
    assert "passed_fence_damage_over" in failing_checks(store)


def test_fencingops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(
        seeded_engine, make_fence_line_inspection, "r10fencingops1", "fence_line_inspection"
    )
    assert_duplicate(seeded_engine, make_mesh_repair_batch, "r10fencingops2", "mesh_repair_batch")
    assert_duplicate(
        seeded_engine, make_post_replacement_record, "r10fencingops3", "post_replacement_record"
    )
    assert_duplicate(
        seeded_engine, make_signage_audit_record, "r10fencingops4", "signage_audit_record"
    )
    assert_duplicate(seeded_engine, make_barbed_wire_check, "r10fencingops5", "barbed_wire_check")


def test_fencingops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "fencingops",
        (
            "fence_line_inspection",
            "mesh_repair_batch",
            "post_replacement_record",
            "signage_audit_record",
            "barbed_wire_check",
        ),
        (
            "fence_metres_checked",
            "mesh_cost_cents",
            "fence_post_cost_cents",
            "signs_present",
            "wire_spans_checked",
        ),
    )
