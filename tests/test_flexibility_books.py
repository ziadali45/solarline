"""Flexibility book, checks, invariants and CLI outcomes."""

import json

import pytest

from solarline import checks, errors, reports, services_flexibility
from solarline.engine import Engine
from solarline.store import Store
from tests import conftest as makers
from tests.conftest import RunCli, cli_create_attempt, cli_site, seed_cli


def _seed_flexibility(engine: Engine) -> None:
    makers.make_curtailment_instruction(engine)
    engine.transition("curtailment_instruction", "cur1", "acknowledged", "boss")
    services_flexibility.comply_curtailment(engine, "cur1", 1900000, "boss")
    makers.make_flexibility_offer(engine)
    services_flexibility.submit_flexibility_offer(engine, "flex1", "boss")
    engine.transition("flexibility_offer", "flex1", "accepted", "boss")
    makers.make_balancing_action(engine)
    engine.transition("balancing_action", "bal1", "delivered", "boss")
    services_flexibility.settle_balancing_action(engine, "bal1", "boss")
    makers.make_export_limit(engine)
    services_flexibility.activate_export_limit(engine, "exp1", "boss")
    makers.make_ancillary_contract(engine)
    services_flexibility.activate_ancillary_contract(engine, "anc1", "boss")


def test_flexibility_book_compliance_and_settlement(seeded_engine: Engine, store: Store) -> None:
    _seed_flexibility(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "flexibility", "2027-12-01")
    assert book["curtailment_compliance_bp"] == 10_000
    assert book["accepted_offers_by_market"][0]["capacity_w"] == 1500000
    assert book["balancing_delivery_bp"] == 9800
    assert book["balancing_settlement_cents"] == 42630
    assert book["export_limits_expiring"] == []
    assert book["ancillary_capacity_w"] == 1000000


def test_flexibility_checks_catch_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_flexibility(seeded_engine)
    store.execute("UPDATE balancing_action SET delivered_wh = 100 WHERE id = 'bal1'")
    result = checks.run_checks(store, "2027-12-01")
    failing = {c["check"] for c in result["checks"] if c["status"] == "fail"}
    assert "settled_balancing_outside_tolerance" in failing


def test_flexibility_invariants_refuse_duplicates(seeded_engine: Engine) -> None:
    makers.make_curtailment_instruction(seeded_engine)
    with pytest.raises(errors.RefusalError) as caught:
        makers.make_curtailment_instruction(seeded_engine, "cur2")
    assert caught.value.code == "duplicate_curtailment_instruction"
    makers.make_export_limit(seeded_engine)
    services_flexibility.activate_export_limit(seeded_engine, "exp1", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        makers.make_export_limit(seeded_engine, "exp2")
    assert caught.value.code == "duplicate_export_limit"


def test_flexibility_cli_round_trip(run_cli: RunCli) -> None:
    seed_cli(run_cli)
    cli_site(run_cli)
    code, _, err = cli_create_attempt(run_cli, "export_limit", "exp1")
    assert code == 0, err
    code, out, err = run_cli("--json", "activate-export-limit", "exp1")
    assert code == 0, err
    assert json.loads(out)["state"] == "active"
    code, out, err = run_cli("--json", "report", "flexibility", "--as-of", "2027-12-01")
    assert code == 0, err
    assert json.loads(out)["export_limits_expiring"] == []
