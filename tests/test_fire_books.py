"""Fire safety book, checks and CLI assert outcomes."""

import json

from solarline import checks, reports, services_fire
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_duplicate,
    bootstrap_cli,
    cli_seed_record,
    cli_site,
    make_dc_isolator_inspection,
    make_fire_break_inspection,
    make_fire_risk_assessment,
    make_thermal_runaway_plan,
)


def _seed_fire(engine: Engine) -> None:
    make_fire_risk_assessment(engine, "r8fire1")
    services_fire.issue_fire_assessment(engine, "r8fire1", "boss")
    make_dc_isolator_inspection(engine, "r8fire2")
    engine.transition("dc_isolator_inspection", "r8fire2", "inspected", "boss")
    services_fire.pass_dc_isolator(engine, "r8fire2", "boss")
    make_thermal_runaway_plan(engine, "r8fire3")
    services_fire.approve_runaway_plan(engine, "r8fire3", "boss")
    make_fire_break_inspection(engine, "r8fire4")
    engine.transition("fire_break_inspection", "r8fire4", "inspected", "boss")
    services_fire.close_fire_break(engine, "r8fire4", "boss")


def test_fire_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_fire(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "fire", "2027-12-31")
    assert book["fire_assessments_issued"] == 1
    assert book["isolators_inspected"] == 1
    assert book["runaway_plans_approved"] == 1
    assert book["fire_breaks_closed"] == 1


def test_fire_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_fire(seeded_engine)
    result = checks.run_checks(store, "2027-12-31")
    failing = {c["check"] for c in result["checks"] if c["status"] == "fail"}
    assert "issued_fire_high_open_actions" not in failing
    assert "passed_isolator_over_limit" not in failing
    assert "approved_runaway_separation_short" not in failing
    assert "closed_fire_break_blocked" not in failing
    store.execute(
        "UPDATE fire_risk_assessment SET risk = 'high', open_actions = 3 WHERE id = 'r8fire1'"
    )
    result = checks.run_checks(store, "2027-12-31")
    failing = {c["check"] for c in result["checks"] if c["status"] == "fail"}
    assert "issued_fire_high_open_actions" in failing


def test_fire_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(seeded_engine, make_fire_risk_assessment, "r8fire1", "fire_risk_assessment")
    assert_duplicate(
        seeded_engine, make_dc_isolator_inspection, "r8fire2", "dc_isolator_inspection"
    )
    assert_duplicate(seeded_engine, make_thermal_runaway_plan, "r8fire3", "thermal_runaway_plan")
    assert_duplicate(seeded_engine, make_fire_break_inspection, "r8fire4", "fire_break_inspection")


def test_fire_cli_report(run_cli: RunCli) -> None:
    bootstrap_cli(run_cli)
    cli_site(run_cli)
    cli_seed_record(run_cli, "fire_risk_assessment", "r8fire1")
    cli_seed_record(run_cli, "dc_isolator_inspection", "r8fire2")
    cli_seed_record(run_cli, "thermal_runaway_plan", "r8fire3")
    cli_seed_record(run_cli, "fire_break_inspection", "r8fire4")
    code, out, err = run_cli("--json", "report", "fire", "--as-of", "2027-12-31")
    assert code == 0, err
    book = json.loads(out)
    assert "fire_assessments_issued" in book
    assert "isolators_inspected" in book
    assert "runaway_plans_approved" in book
    assert "fire_breaks_closed" in book
