"""Lockout operations book, checks and CLI assert outcomes."""

from solarline import reports, services_lockoutops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_hasp_replacement_batch,
    make_isolation_verification,
    make_lockout_audit_record,
    make_stored_energy_review,
    make_tag_station_check,
)


def _seed_lockoutops(engine: Engine) -> None:
    make_lockout_audit_record(engine, "r10lockoutops1")
    services_lockoutops.review_lockout_audit_record(engine, "r10lockoutops1", "boss")
    make_isolation_verification(engine, "r10lockoutops2")
    services_lockoutops.accept_isolation_verification(engine, "r10lockoutops2", "boss")
    make_tag_station_check(engine, "r10lockoutops3")
    services_lockoutops.verify_tag_station_check(engine, "r10lockoutops3", "boss")
    make_hasp_replacement_batch(engine, "r10lockoutops4")
    services_lockoutops.complete_hasp_replacement_batch(engine, "r10lockoutops4", "boss")
    make_stored_energy_review(engine, "r10lockoutops5")
    services_lockoutops.accept_stored_energy_review(engine, "r10lockoutops5", "boss")


def test_lockoutops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_lockoutops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "lockoutops", "2027-12-31")
    assert book["locks_checked"] == 64
    assert book["isolation_points_verified"] == 12
    assert book["tag_stations_stocked"] == 10
    assert book["hasp_cost_cents"] == 160000
    assert book["energy_sources_checked"] == 26


def test_lockoutops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_lockoutops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "reviewed_missing_locks_over",
            "accepted_isolation_short",
            "verified_tag_stations_empty",
            "completed_hasp_short",
            "accepted_live_sources_over",
        ),
    )
    store.execute("UPDATE lockout_audit_record SET locks_missing = 85 WHERE id = 'r10lockoutops1'")
    assert "reviewed_missing_locks_over" in failing_checks(store)


def test_lockoutops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(
        seeded_engine, make_lockout_audit_record, "r10lockoutops1", "lockout_audit_record"
    )
    assert_duplicate(
        seeded_engine, make_isolation_verification, "r10lockoutops2", "isolation_verification"
    )
    assert_duplicate(seeded_engine, make_tag_station_check, "r10lockoutops3", "tag_station_check")
    assert_duplicate(
        seeded_engine, make_hasp_replacement_batch, "r10lockoutops4", "hasp_replacement_batch"
    )
    assert_duplicate(
        seeded_engine, make_stored_energy_review, "r10lockoutops5", "stored_energy_review"
    )


def test_lockoutops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "lockoutops",
        (
            "lockout_audit_record",
            "isolation_verification",
            "tag_station_check",
            "hasp_replacement_batch",
            "stored_energy_review",
        ),
        (
            "locks_checked",
            "isolation_points_verified",
            "tag_stations_stocked",
            "hasp_cost_cents",
            "energy_sources_checked",
        ),
    )
