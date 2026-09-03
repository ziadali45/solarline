"""Corrosion operations book, checks and CLI assert outcomes."""

from solarline import reports, services_corrosionops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_anode_replacement_record,
    make_coating_thickness_check,
    make_corrosion_rate_review,
    make_galvanising_audit,
    make_rust_treatment_batch,
)


def _seed_corrosionops(engine: Engine) -> None:
    make_coating_thickness_check(engine, "r10corrosionops1")
    services_corrosionops.verify_coating_thickness_check(engine, "r10corrosionops1", "boss")
    make_rust_treatment_batch(engine, "r10corrosionops2")
    services_corrosionops.complete_rust_treatment_batch(engine, "r10corrosionops2", "boss")
    make_galvanising_audit(engine, "r10corrosionops3")
    services_corrosionops.pass_galvanising_audit(engine, "r10corrosionops3", "boss")
    make_anode_replacement_record(engine, "r10corrosionops4")
    services_corrosionops.complete_anode_replacement_record(engine, "r10corrosionops4", "boss")
    make_corrosion_rate_review(engine, "r10corrosionops5")
    services_corrosionops.accept_corrosion_rate_review(engine, "r10corrosionops5", "boss")


def test_corrosionops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_corrosionops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "corrosionops", "2027-12-31")
    assert book["coating_thickness_um"] == 86
    assert book["rust_treatment_cost_cents"] == 560000
    assert book["galvanising_samples_passed"] == 24
    assert book["anode_cost_cents"] == 290000
    assert book["corrosion_rate_um"] == 18


def test_corrosionops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_corrosionops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "verified_coating_thin",
            "completed_rust_treatment_short",
            "passed_galvanising_failed",
            "completed_anode_short",
            "accepted_corrosion_rate_over",
        ),
    )
    store.execute(
        "UPDATE coating_thickness_check SET thickness_um = 41 WHERE id = 'r10corrosionops1'"
    )
    assert "verified_coating_thin" in failing_checks(store)


def test_corrosionops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(
        seeded_engine, make_coating_thickness_check, "r10corrosionops1", "coating_thickness_check"
    )
    assert_duplicate(
        seeded_engine, make_rust_treatment_batch, "r10corrosionops2", "rust_treatment_batch"
    )
    assert_duplicate(seeded_engine, make_galvanising_audit, "r10corrosionops3", "galvanising_audit")
    assert_duplicate(
        seeded_engine, make_anode_replacement_record, "r10corrosionops4", "anode_replacement_record"
    )
    assert_duplicate(
        seeded_engine, make_corrosion_rate_review, "r10corrosionops5", "corrosion_rate_review"
    )


def test_corrosionops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "corrosionops",
        (
            "coating_thickness_check",
            "rust_treatment_batch",
            "galvanising_audit",
            "anode_replacement_record",
            "corrosion_rate_review",
        ),
        (
            "coating_thickness_um",
            "rust_treatment_cost_cents",
            "galvanising_samples_passed",
            "anode_cost_cents",
            "corrosion_rate_um",
        ),
    )
