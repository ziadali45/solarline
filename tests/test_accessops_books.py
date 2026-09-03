"""Access operations book, checks and CLI assert outcomes."""

from solarline import reports, services_accessops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_bridge_inspection_record,
    make_gate_maintenance_record,
    make_track_repair_record,
    make_wayfinding_sign_audit,
    make_winter_gritting_round,
)


def _seed_accessops(engine: Engine) -> None:
    make_track_repair_record(engine, "r10accessops1")
    services_accessops.complete_track_repair_record(engine, "r10accessops1", "boss")
    make_gate_maintenance_record(engine, "r10accessops2")
    services_accessops.complete_gate_maintenance_record(engine, "r10accessops2", "boss")
    make_bridge_inspection_record(engine, "r10accessops3")
    services_accessops.pass_bridge_inspection_record(engine, "r10accessops3", "boss")
    make_wayfinding_sign_audit(engine, "r10accessops4")
    services_accessops.review_wayfinding_sign_audit(engine, "r10accessops4", "boss")
    make_winter_gritting_round(engine, "r10accessops5")
    services_accessops.complete_winter_gritting_round(engine, "r10accessops5", "boss")


def test_accessops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_accessops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "accessops", "2027-12-31")
    assert book["track_metres_repaired"] == 640
    assert book["gates_serviced"] == 22
    assert book["bridges_checked"] == 7
    assert book["signs_checked"] == 118
    assert book["gritting_routes"] == 12


def test_accessops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_accessops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "completed_track_repair_short",
            "completed_gate_maintenance_short",
            "passed_bridge_failures_over",
            "reviewed_signs_over",
            "completed_gritting_short",
        ),
    )
    store.execute("UPDATE track_repair_record SET metres_repaired = 260 WHERE id = 'r10accessops1'")
    assert "completed_track_repair_short" in failing_checks(store)


def test_accessops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(
        seeded_engine, make_track_repair_record, "r10accessops1", "track_repair_record"
    )
    assert_duplicate(
        seeded_engine, make_gate_maintenance_record, "r10accessops2", "gate_maintenance_record"
    )
    assert_duplicate(
        seeded_engine, make_bridge_inspection_record, "r10accessops3", "bridge_inspection_record"
    )
    assert_duplicate(
        seeded_engine, make_wayfinding_sign_audit, "r10accessops4", "wayfinding_sign_audit"
    )
    assert_duplicate(
        seeded_engine, make_winter_gritting_round, "r10accessops5", "winter_gritting_round"
    )


def test_accessops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "accessops",
        (
            "track_repair_record",
            "gate_maintenance_record",
            "bridge_inspection_record",
            "wayfinding_sign_audit",
            "winter_gritting_round",
        ),
        (
            "track_metres_repaired",
            "gates_serviced",
            "bridges_checked",
            "signs_checked",
            "gritting_routes",
        ),
    )
