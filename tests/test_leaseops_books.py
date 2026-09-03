"""Lease operations book, checks and CLI assert outcomes."""

from solarline import reports, services_leaseops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_boundary_inspection_record,
    make_land_restoration_check,
    make_lease_obligation_review,
    make_rent_review_record,
    make_wayleave_audit_record,
)


def _seed_leaseops(engine: Engine) -> None:
    make_lease_obligation_review(engine, "r10leaseops1")
    services_leaseops.accept_lease_obligation_review(engine, "r10leaseops1", "boss")
    make_boundary_inspection_record(engine, "r10leaseops2")
    services_leaseops.verify_boundary_inspection_record(engine, "r10leaseops2", "boss")
    make_rent_review_record(engine, "r10leaseops3")
    services_leaseops.settle_rent_review_record(engine, "r10leaseops3", "boss")
    make_wayleave_audit_record(engine, "r10leaseops4")
    services_leaseops.review_wayleave_audit_record(engine, "r10leaseops4", "boss")
    make_land_restoration_check(engine, "r10leaseops5")
    services_leaseops.complete_land_restoration_check(engine, "r10leaseops5", "boss")


def test_leaseops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_leaseops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "leaseops", "2027-12-31")
    assert book["lease_obligations_met"] == 23
    assert book["boundary_markers_checked"] == 64
    assert book["rent_agreed_total_cents"] == 4820000
    assert book["wayleaves_checked"] == 19
    assert book["hectares_restored"] == 38


def test_leaseops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_leaseops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "accepted_lease_obligations_short",
            "verified_markers_over",
            "settled_rent_review_short",
            "reviewed_wayleaves_over",
            "completed_restoration_short",
        ),
    )
    store.execute(
        "UPDATE lease_obligation_review SET obligations_met = 11 WHERE id = 'r10leaseops1'"
    )
    assert "accepted_lease_obligations_short" in failing_checks(store)


def test_leaseops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(
        seeded_engine, make_lease_obligation_review, "r10leaseops1", "lease_obligation_review"
    )
    assert_duplicate(
        seeded_engine, make_boundary_inspection_record, "r10leaseops2", "boundary_inspection_record"
    )
    assert_duplicate(seeded_engine, make_rent_review_record, "r10leaseops3", "rent_review_record")
    assert_duplicate(
        seeded_engine, make_wayleave_audit_record, "r10leaseops4", "wayleave_audit_record"
    )
    assert_duplicate(
        seeded_engine, make_land_restoration_check, "r10leaseops5", "land_restoration_check"
    )


def test_leaseops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "leaseops",
        (
            "lease_obligation_review",
            "boundary_inspection_record",
            "rent_review_record",
            "wayleave_audit_record",
            "land_restoration_check",
        ),
        (
            "lease_obligations_met",
            "boundary_markers_checked",
            "rent_agreed_total_cents",
            "wayleaves_checked",
            "hectares_restored",
        ),
    )
