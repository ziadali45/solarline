"""Safety operations book, checks and CLI assert outcomes."""

from solarline import reports, services_safetyops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_confined_space_entry,
    make_incident_action,
    make_lifting_plan,
    make_permit_audit,
)


def _seed_safetyops(engine: Engine) -> None:
    make_permit_audit(engine, "r8safetyops1")
    engine.transition("permit_audit", "r8safetyops1", "audited", "boss")
    services_safetyops.close_permit_audit(engine, "r8safetyops1", "boss")
    make_lifting_plan(engine, "r8safetyops2")
    services_safetyops.approve_lifting_plan(engine, "r8safetyops2", "boss")
    make_confined_space_entry(engine, "r8safetyops3")
    services_safetyops.enter_confined_space(engine, "r8safetyops3", "boss")
    make_incident_action(engine, "r8safetyops4")
    services_safetyops.verify_incident_action(engine, "r8safetyops4", "boss")


def test_safetyops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_safetyops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "safetyops", "2027-12-31")
    assert book["permits_audited"] == 18
    assert book["lifting_plans_approved"] == 1
    assert book["confined_entries"] == 0
    assert book["incident_actions_verified"] == 1


def test_safetyops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_safetyops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "closed_permit_audit_open",
            "approved_lift_over_capacity",
            "entered_confined_oxygen_low",
            "verified_incident_action_late",
        ),
    )
    store.execute("UPDATE permit_audit SET findings_closed = 0 WHERE id = 'r8safetyops1'")
    assert "closed_permit_audit_open" in failing_checks(store)


def test_safetyops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(seeded_engine, make_permit_audit, "r8safetyops1", "permit_audit")
    assert_duplicate(seeded_engine, make_lifting_plan, "r8safetyops2", "lifting_plan")
    assert_duplicate(
        seeded_engine, make_confined_space_entry, "r8safetyops3", "confined_space_entry"
    )
    assert_duplicate(seeded_engine, make_incident_action, "r8safetyops4", "incident_action")


def test_safetyops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "safetyops",
        ("permit_audit", "lifting_plan", "confined_space_entry", "incident_action"),
        (
            "permits_audited",
            "lifting_plans_approved",
            "confined_entries",
            "incident_actions_verified",
        ),
    )
