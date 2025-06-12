"""Repowering book, checks, invariants and CLI outcomes."""

import json

import pytest

from solarline import checks, errors, reports, services_repowering
from solarline.engine import Engine
from solarline.store import Store
from tests import conftest as makers
from tests.conftest import RunCli, cli_create_attempt, cli_site, seed_cli


def _seed_repowering(engine: Engine) -> None:
    makers.make_repowering_assessment(engine)
    engine.transition("repowering_assessment", "rep1", "in_progress", "boss")
    services_repowering.issue_repowering_assessment(engine, "rep1", "boss")
    makers.make_module_replacement_programme(engine)
    engine.transition("module_replacement_programme", "mrp1", "in_progress", "boss")
    services_repowering.record_modules_replaced(engine, "mrp1", 2100, "boss")
    makers.make_inverter_upgrade(engine)
    engine.transition("inverter_upgrade", "invup1", "installed", "boss")
    services_repowering.commission_inverter_upgrade(engine, "invup1", "boss")
    makers.make_yield_uplift_record(engine)
    engine.transition("yield_uplift_record", "uplift1", "reported", "boss")
    services_repowering.verify_yield_uplift(engine, "uplift1", "boss")


def test_repowering_book_gain_and_progress(seeded_engine: Engine, store: Store) -> None:
    _seed_repowering(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "repowering", "2028-04-01")
    assert book["assessments_issued"] == 1
    assert book["capacity_gain_w"] == 900000
    assert book["projected_gain_kwh"] == 950000
    assert book["programmes_in_progress"][0]["progress_bp"] == 5000
    assert book["verified_uplift_bp"] == 2256
    assert book["inverter_capacity_gain_w"] == 600000


def test_repowering_checks_catch_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_repowering(seeded_engine)
    store.execute(
        "UPDATE module_replacement_programme SET modules_replaced = 9999 WHERE id = 'mrp1'"
    )
    result = checks.run_checks(store, "2028-04-01")
    failing = {c["check"] for c in result["checks"] if c["status"] == "fail"}
    assert "replaced_exceeds_planned_modules" in failing


def test_repowering_invariants_refuse_duplicates(seeded_engine: Engine) -> None:
    makers.make_module_replacement_programme(seeded_engine)
    with pytest.raises(errors.RefusalError) as caught:
        makers.make_module_replacement_programme(seeded_engine, "mrp2")
    assert caught.value.code == "duplicate_replacement_programme"
    makers.make_yield_uplift_record(seeded_engine)
    with pytest.raises(errors.RefusalError) as caught:
        makers.make_yield_uplift_record(seeded_engine, "uplift2")
    assert caught.value.code == "duplicate_yield_uplift"


def test_repowering_cli_round_trip(run_cli: RunCli) -> None:
    seed_cli(run_cli)
    cli_site(run_cli)
    code, _, err = cli_create_attempt(run_cli, "module_replacement_programme", "mrp1")
    assert code == 0, err
    code, _, err = run_cli(
        "module_replacement_programme", "transition", "mrp1", "--to", "in_progress"
    )
    assert code == 0, err
    code, out, err = run_cli(
        "--json", "record-modules-replaced", "mrp1", "--modules-replaced", "2100"
    )
    assert code == 0, err
    assert json.loads(out)["modules_replaced"] == 2100
    code, out, err = run_cli("--json", "report", "repowering", "--as-of", "2028-04-01")
    assert code == 0, err
    assert json.loads(out)["programmes_in_progress"][0]["progress_bp"] == 5000
