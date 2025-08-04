"""Electrical design review book, checks and CLI assert outcomes."""

import json

import pytest

from solarline import checks, errors, reports
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    bootstrap_cli,
    cli_seed_record,
    cli_site,
    make_cable_schedule,
    make_earthing_design,
    make_electrical_design_review,
    make_protection_coordination_study,
)


def _seed_design(engine: Engine) -> None:
    make_electrical_design_review(engine, "r8design1")
    engine.transition("electrical_design_review", "r8design1", "in_review", "boss")
    from solarline import services_design

    services_design.approve_design_review(engine, "r8design1", "boss")
    make_cable_schedule(engine, "r8design2")
    engine.transition("cable_schedule", "r8design2", "checked", "boss")
    from solarline import services_design

    services_design.issue_cable_schedule(engine, "r8design2", "boss")
    make_protection_coordination_study(engine, "r8design3")
    from solarline import services_design

    services_design.issue_coordination_study(engine, "r8design3", "boss")
    make_earthing_design(engine, "r8design4")
    from solarline import services_design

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
    result = checks.run_checks(store, "2027-12-31")
    failing = {c["check"] for c in result["checks"] if c["status"] == "fail"}
    assert "approved_design_comments_open" not in failing
    assert "issued_cable_drop_over_limit" not in failing
    assert "issued_coordination_inadequate" not in failing
    assert "approved_earthing_over_target" not in failing
    store.execute("UPDATE electrical_design_review SET open_comments = 2 WHERE id = 'r8design1'")
    result = checks.run_checks(store, "2027-12-31")
    failing = {c["check"] for c in result["checks"] if c["status"] == "fail"}
    assert "approved_design_comments_open" in failing


def test_design_duplicate_refused(seeded_engine: Engine) -> None:
    make_electrical_design_review(seeded_engine, "r8design1")
    with pytest.raises(errors.RefusalError) as caught:
        make_electrical_design_review(seeded_engine, "r8design1dup")
    assert caught.value.code == "duplicate_electrical_design_review"
    make_cable_schedule(seeded_engine, "r8design2")
    with pytest.raises(errors.RefusalError) as caught:
        make_cable_schedule(seeded_engine, "r8design2dup")
    assert caught.value.code == "duplicate_cable_schedule"
    make_protection_coordination_study(seeded_engine, "r8design3")
    with pytest.raises(errors.RefusalError) as caught:
        make_protection_coordination_study(seeded_engine, "r8design3dup")
    assert caught.value.code == "duplicate_protection_coordination_study"
    make_earthing_design(seeded_engine, "r8design4")
    with pytest.raises(errors.RefusalError) as caught:
        make_earthing_design(seeded_engine, "r8design4dup")
    assert caught.value.code == "duplicate_earthing_design"


def test_design_cli_report(run_cli: RunCli) -> None:
    bootstrap_cli(run_cli)
    cli_site(run_cli)
    cli_seed_record(run_cli, "electrical_design_review", "r8design1")
    cli_seed_record(run_cli, "cable_schedule", "r8design2")
    cli_seed_record(run_cli, "protection_coordination_study", "r8design3")
    cli_seed_record(run_cli, "earthing_design", "r8design4")
    code, out, err = run_cli("--json", "report", "design", "--as-of", "2027-12-31")
    assert code == 0, err
    book = json.loads(out)
    assert "designs_approved" in book
    assert "cable_schedules_issued" in book
    assert "coordination_studies_issued" in book
    assert "earthing_designs_approved" in book
