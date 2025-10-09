"""Electrical design review book, checks and CLI assert outcomes."""

from solarline import reports, services_design
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_cable_schedule,
    make_earthing_design,
    make_electrical_design_review,
    make_protection_coordination_study,
)


def _seed_design(engine: Engine) -> None:
    make_electrical_design_review(engine, "r8design1")
    engine.transition("electrical_design_review", "r8design1", "in_review", "boss")
    services_design.approve_design_review(engine, "r8design1", "boss")
    make_cable_schedule(engine, "r8design2")
    engine.transition("cable_schedule", "r8design2", "checked", "boss")
    services_design.issue_cable_schedule(engine, "r8design2", "boss")
    make_protection_coordination_study(engine, "r8design3")
    services_design.issue_coordination_study(engine, "r8design3", "boss")
    make_earthing_design(engine, "r8design4")
    services_design.approve_earthing_design(engine, "r8design4", "boss")


def test_design_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_design(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "design", "2027-12-31")
    assert book["designs_approved"] == 1
    assert book["cable_schedules_issued"] == 1
    assert book["coordination_studies_issued"] == 1
    assert book["earthing_designs_approved"] == 1


def test_design_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_design(seeded_engine)
    assert_checks_clean(
        store,
        (
            "approved_design_comments_open",
            "issued_cable_drop_over_limit",
            "issued_coordination_inadequate",
            "approved_earthing_over_target",
        ),
    )
    store.execute("UPDATE electrical_design_review SET open_comments = 2 WHERE id = 'r8design1'")
    assert "approved_design_comments_open" in failing_checks(store)


def test_design_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(
        seeded_engine, make_electrical_design_review, "r8design1", "electrical_design_review"
    )
    assert_duplicate(seeded_engine, make_cable_schedule, "r8design2", "cable_schedule")
    assert_duplicate(
        seeded_engine,
        make_protection_coordination_study,
        "r8design3",
        "protection_coordination_study",
    )
    assert_duplicate(seeded_engine, make_earthing_design, "r8design4", "earthing_design")


def test_design_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "design",
        (
            "electrical_design_review",
            "cable_schedule",
            "protection_coordination_study",
            "earthing_design",
        ),
        (
            "designs_approved",
            "cable_schedules_issued",
            "coordination_studies_issued",
            "earthing_designs_approved",
        ),
    )
