"""End-of-life book, checks, invariants and CLI assert outcomes."""

import json

import pytest

from solarline import checks, errors, reports, services_eol
from solarline.engine import Engine
from solarline.store import Store
from tests import conftest as makers
from tests.conftest import RunCli, cli_create_attempt, cli_site, seed_cli


def _seed_eol(engine: Engine) -> None:
    makers.make_decommissioning_plan(engine)
    services_eol.approve_decommissioning(engine, "decom1", "boss")
    makers.make_recycling_batch(engine)
    engine.transition("recycling_batch", "rec1", "in_transit", "boss")
    services_eol.process_recycling_batch(engine, "rec1", "boss")
    makers.make_waste_transfer_note(engine)
    engine.transition("waste_transfer_note", "wtn1", "collected", "boss")
    services_eol.receive_waste_note(engine, "wtn1", "boss")
    makers.make_material_recovery_record(engine)
    engine.transition("material_recovery_record", "mrr1", "invoiced", "boss")
    services_eol.settle_material_recovery(engine, "mrr1", "boss")


def test_eol_book_mass_balance_and_proceeds(seeded_engine: Engine, store: Store) -> None:
    _seed_eol(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "eol", "2027-06-01")
    assert book["recovery_bp"] == 9000
    assert book["recycling"][0]["mass_recovered_kg"] == 10800
    assert book["proceeds_settled_cents"] == 612000
    assert book["proceeds_outstanding_cents"] == 0
    assert book["waste_open_notes"] == 0
    assert book["overdue_restoration"] == []


def test_eol_checks_catch_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_eol(seeded_engine)
    store.execute("UPDATE recycling_batch SET mass_recovered_kg = 99999 WHERE id = 'rec1'")
    result = checks.run_checks(store, "2027-06-01")
    failing = {c["check"] for c in result["checks"] if c["status"] == "fail"}
    assert "recycling_recovery_exceeds_input" in failing


def test_eol_invariants_refuse_duplicates(seeded_engine: Engine) -> None:
    makers.make_waste_transfer_note(seeded_engine)
    with pytest.raises(errors.RefusalError) as caught:
        makers.make_waste_transfer_note(seeded_engine, "wtn2")
    assert caught.value.code == "duplicate_waste_note"
    makers.make_decommissioning_plan(seeded_engine)
    with pytest.raises(errors.RefusalError) as caught:
        makers.make_decommissioning_plan(seeded_engine, "decom2")
    assert caught.value.code == "duplicate_decommissioning_plan"


def test_eol_cli_round_trip(run_cli: RunCli) -> None:
    seed_cli(run_cli)
    cli_site(run_cli)
    code, _, err = cli_create_attempt(run_cli, "decommissioning_plan", "decom1")
    assert code == 0, err
    code, out, err = run_cli("--json", "approve-decommissioning", "decom1")
    assert code == 0, err
    assert json.loads(out)["state"] == "approved"
    code, out, err = run_cli("--json", "report", "eol", "--as-of", "2027-06-01")
    assert code == 0, err
    assert json.loads(out)["plans"][0]["panels"] == 4200
