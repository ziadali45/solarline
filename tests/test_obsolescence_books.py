"""Obsolescence book, checks, invariants and CLI outcomes."""

import json

import pytest

from solarline import checks, errors, reports, services_obsolescence
from solarline.engine import Engine
from solarline.store import Store
from tests import conftest as makers
from tests.conftest import RunCli, cli_create_attempt, seed_cli


def _seed_obsolescence(engine: Engine) -> None:
    makers.make_obsolescence_notice(engine)
    makers.make_last_time_buy(engine)
    services_obsolescence.approve_last_time_buy(engine, "ltb1", "boss")
    makers.make_spare_forecast(engine)
    services_obsolescence.issue_spare_forecast(engine, "fc1", "boss")
    makers.make_supersession(engine)
    engine.transition("supersession", "sup1", "approved", "boss")
    services_obsolescence.make_supersession_effective(engine, "sup1", "boss")


def test_obsolescence_book_shortfall_and_spend(seeded_engine: Engine, store: Store) -> None:
    _seed_obsolescence(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "obsolescence", "2027-12-15")
    assert book["notices_by_severity"][0]["open_notices"] == 1
    assert [row["id"] for row in book["notices_past_last_order"]] == ["obs1"]
    assert book["forecast_shortfalls"][0]["expected_demand"] == 65
    assert book["total_shortfall"] == 56
    assert book["buys_committed_cents"] == 14 * 320000
    assert book["supersessions_effective"] == 1


def test_obsolescence_checks_catch_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_obsolescence(seeded_engine)
    store.execute("UPDATE supersession SET compatibility = 'none' WHERE id = 'sup1'")
    result = checks.run_checks(store, "2027-12-15")
    failing = {c["check"] for c in result["checks"] if c["status"] == "fail"}
    assert "effective_supersession_incompatible" in failing


def test_obsolescence_invariants_refuse_duplicates(seeded_engine: Engine) -> None:
    makers.make_obsolescence_notice(seeded_engine)
    with pytest.raises(errors.RefusalError) as caught:
        makers.make_obsolescence_notice(seeded_engine, "obs2")
    assert caught.value.code == "duplicate_obsolescence_notice"
    makers.make_spare_forecast(seeded_engine)
    services_obsolescence.issue_spare_forecast(seeded_engine, "fc1", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        makers.make_spare_forecast(seeded_engine, "fc2")
    assert caught.value.code == "duplicate_spare_forecast"


def test_obsolescence_cli_round_trip(run_cli: RunCli) -> None:
    seed_cli(run_cli)
    code, _, err = cli_create_attempt(run_cli, "obsolescence_notice", "obs1")
    assert code == 0, err
    code, _, err = cli_create_attempt(run_cli, "spare_forecast", "fc1")
    assert code == 0, err
    code, out, err = run_cli("--json", "issue-spare-forecast", "fc1")
    assert code == 0, err
    assert json.loads(out)["state"] == "issued"
    code, out, err = run_cli("--json", "report", "obsolescence", "--as-of", "2027-09-01")
    assert code == 0, err
    assert json.loads(out)["total_shortfall"] == 56
