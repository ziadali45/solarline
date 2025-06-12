"""Protection book, checks, invariants and CLI outcomes."""

import json

import pytest

from solarline import checks, errors, reports, services_protection
from solarline.engine import Engine
from solarline.store import Store
from tests import conftest as makers
from tests.conftest import RunCli, cli_create_attempt, cli_site, seed_cli


def _seed_protection(engine: Engine) -> None:
    makers.make_lightning_protection(engine)
    engine.transition("lightning_protection", "lp1", "installed", "boss")
    makers.make_earthing_test(engine)
    engine.transition("earthing_test", "earth1", "recorded", "boss")
    services_protection.verify_earthing_test(engine, "earth1", "boss")
    makers.make_surge_device(engine)
    makers.make_arc_flash_study(engine)
    engine.transition("arc_flash_study", "arc1", "in_progress", "boss")
    services_protection.issue_arc_flash_study(engine, "arc1", "boss")


def test_protection_book_currency(seeded_engine: Engine, store: Store) -> None:
    _seed_protection(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "protection", "2028-07-01")
    assert [row["id"] for row in book["lightning_inspection_overdue"]] == ["lp1"]
    assert book["earthing_pass_bp"] == 10_000
    assert book["highest_earth_resistance_milliohm"] == 820
    assert book["surge_by_type"][0]["devices"] == 1
    assert book["arc_flash_issued"] == 1


def test_protection_checks_catch_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_protection(seeded_engine)
    store.execute("UPDATE earthing_test SET resistance_milliohm = 5000 WHERE id = 'earth1'")
    result = checks.run_checks(store, "2028-07-01")
    failing = {c["check"] for c in result["checks"] if c["status"] == "fail"}
    assert "verified_earthing_verdict_mismatch" in failing
    assert "lightning_inspection_overdue" in failing


def test_protection_invariants_refuse_duplicates(seeded_engine: Engine) -> None:
    makers.make_lightning_protection(seeded_engine)
    with pytest.raises(errors.RefusalError) as caught:
        makers.make_lightning_protection(seeded_engine, "lp2")
    assert caught.value.code == "duplicate_lightning_protection"
    makers.make_surge_device(seeded_engine)
    with pytest.raises(errors.RefusalError) as caught:
        makers.make_surge_device(seeded_engine, "spd2")
    assert caught.value.code == "duplicate_surge_device"


def test_protection_cli_round_trip(run_cli: RunCli) -> None:
    seed_cli(run_cli)
    cli_site(run_cli)
    code, _, err = cli_create_attempt(run_cli, "earthing_test", "earth1")
    assert code == 0, err
    code, _, err = run_cli("earthing_test", "transition", "earth1", "--to", "recorded")
    assert code == 0, err
    code, out, err = run_cli("--json", "verify-earthing-test", "earth1")
    assert code == 0, err
    assert json.loads(out)["state"] == "verified"
    code, out, err = run_cli("--json", "report", "protection", "--as-of", "2027-07-01")
    assert code == 0, err
    assert json.loads(out)["earthing_verified"] == 1
