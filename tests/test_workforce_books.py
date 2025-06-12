"""Workforce books, checks, invariants and CLI assert outcomes."""

import json

import pytest

from solarline import checks, errors, reports, services_workforce
from solarline.engine import Engine
from solarline.store import Store
from tests import conftest as makers
from tests.conftest import RunCli, cli_create_attempt, seed_cli


def _seed_workforce(engine: Engine) -> None:
    makers.make_subcontractor(engine)
    services_workforce.approve_subcontractor(engine, "sub1", "2027-03-01", "boss")
    makers.make_staff_member(engine, "ops-lead", "Olive Lead", "operations")
    makers.make_timesheet(engine)
    services_workforce.submit_timesheet(engine, "ts1", "boss")
    services_workforce.approve_timesheet(engine, "ts1", "ops-lead")
    makers.make_expense_claim(engine)
    engine.transition("expense_claim", "exp1", "submitted", "boss")
    makers.make_vehicle(engine)


def test_workforce_book_hours_and_expenses(seeded_engine: Engine, store: Store) -> None:
    _seed_workforce(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "workforce", "2028-06-01")
    assert book["minutes_worked"] == 2400
    assert book["overtime_bp"] == 750
    assert book["expenses_outstanding_cents"] == 8640
    assert [row["id"] for row in book["insurance_lapsed"]] == ["sub1"]
    assert book["by_trade"][0]["approved_day_rate_cents"] == 45_000


def test_fleet_book_attention_list(seeded_engine: Engine, store: Store) -> None:
    _seed_workforce(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "fleet", "2028-06-01")
    assert book["vehicle_count"] == 1
    assert book["active_bp"] == 10_000
    assert [row["id"] for row in book["needs_attention"]] == ["van1"]


def test_workforce_checks_catch_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_workforce(seeded_engine)
    store.execute("UPDATE timesheet SET overtime_minutes = 9999 WHERE id = 'ts1'")
    result = checks.run_checks(store, "2028-06-01")
    failing = {c["check"] for c in result["checks"] if c["status"] == "fail"}
    assert "timesheet_overtime_exceeds_worked" in failing
    assert "active_vehicle_mot_lapsed" in failing
    assert "approved_subcontractor_insurance_lapsed" in failing


def test_workforce_invariants_refuse_duplicates(seeded_engine: Engine) -> None:
    makers.make_vehicle(seeded_engine)
    with pytest.raises(errors.RefusalError) as caught:
        makers.make_vehicle(seeded_engine, "van2")
    assert caught.value.code == "duplicate_vehicle"
    makers.make_timesheet(seeded_engine)
    with pytest.raises(errors.RefusalError) as caught:
        makers.make_timesheet(seeded_engine, "ts2")
    assert caught.value.code == "duplicate_timesheet"


def test_workforce_cli_round_trip(run_cli: RunCli) -> None:
    seed_cli(run_cli)
    code, _, err = cli_create_attempt(run_cli, "subcontractor", "sub1")
    assert code == 0, err
    code, out, err = run_cli("--json", "approve-subcontractor", "sub1", "--as-of", "2027-03-01")
    assert code == 0, err
    assert json.loads(out)["state"] == "approved"
    code, out, err = run_cli("--json", "report", "workforce", "--as-of", "2027-06-01")
    assert code == 0, err
    assert json.loads(out)["by_trade"][0]["approved"] == 1
