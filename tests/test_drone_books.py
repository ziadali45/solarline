"""Drone book, checks, invariants and CLI assert outcomes."""

import json

import pytest

from solarline import checks, errors, reports, services_drone
from solarline.engine import Engine
from solarline.store import Store
from tests import conftest as makers
from tests.conftest import RunCli, cli_create_attempt, cli_site, seed_cli


def _seed_drone(engine: Engine) -> None:
    makers.make_drone_flight(engine)
    services_drone.fly_drone(engine, "flight1", "boss")
    makers.make_thermography_survey(engine)
    engine.transition("thermography_survey", "therm1", "captured", "boss")
    engine.transition("thermography_survey", "therm1", "analysed", "boss")
    makers.make_defect_finding(engine)
    services_drone.deliver_thermography(engine, "therm1", "boss")
    makers.make_imagery_delivery(engine)
    services_drone.send_imagery(engine, "img1", "boss")


def test_drone_book_coverage_and_defects(seeded_engine: Engine, store: Store) -> None:
    _seed_drone(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "drone", "2027-07-20")
    assert book["flights_flown"] == 1
    assert book["flown_minutes"] == 95
    assert book["surveys_delivered"] == 1
    assert book["modules_scanned"] == 4200
    assert book["hot_spot_rate_bp"] == 40
    assert book["thinnest_coverage_bp"] == 9850
    assert book["defects_by_severity"][0]["open_defects"] == 1
    assert book["open_critical_defects"] == []


def test_drone_checks_catch_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_drone(seeded_engine)
    store.execute("UPDATE drone_flight SET wind_ms_x10 = 140 WHERE id = 'flight1'")
    result = checks.run_checks(store, "2027-07-20")
    failing = {c["check"] for c in result["checks"] if c["status"] == "fail"}
    assert "flown_over_wind_limit" in failing


def test_drone_invariants_refuse_duplicates(seeded_engine: Engine) -> None:
    makers.make_drone_flight(seeded_engine)
    makers.make_thermography_survey(seeded_engine)
    makers.make_defect_finding(seeded_engine)
    with pytest.raises(errors.RefusalError) as caught:
        makers.make_defect_finding(seeded_engine, "defect2")
    assert caught.value.code == "duplicate_defect_finding"
    makers.make_imagery_delivery(seeded_engine)
    with pytest.raises(errors.RefusalError) as caught:
        makers.make_imagery_delivery(seeded_engine, "img2")
    assert caught.value.code == "duplicate_imagery_delivery"


def test_drone_cli_round_trip(run_cli: RunCli) -> None:
    seed_cli(run_cli)
    cli_site(run_cli)
    code, _, err = cli_create_attempt(run_cli, "drone_flight", "flight1")
    assert code == 0, err
    code, out, err = run_cli("--json", "fly-drone", "flight1")
    assert code == 0, err
    assert json.loads(out)["state"] == "flown"
    code, out, err = run_cli("--json", "report", "drone", "--as-of", "2027-07-20")
    assert code == 0, err
    assert json.loads(out)["flown_minutes"] == 95
