"""Fleet operations book, checks and CLI assert outcomes."""

import json

from solarline import checks, reports, services_fleetops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_duplicate,
    bootstrap_cli,
    cli_seed_record,
    cli_site,
    make_driver_licence_check,
    make_fuel_log,
    make_vehicle_inspection,
    make_vehicle_service_record,
)


def _seed_fleetops(engine: Engine) -> None:
    make_vehicle_inspection(engine, "r8fleetops1")
    engine.transition("vehicle_inspection", "r8fleetops1", "inspected", "boss")
    services_fleetops.pass_vehicle_inspection(engine, "r8fleetops1", "boss")
    make_fuel_log(engine, "r8fleetops2")
    engine.transition("fuel_log", "r8fleetops2", "checked", "boss")
    services_fleetops.post_fuel_log(engine, "r8fleetops2", "boss")
    make_driver_licence_check(engine, "r8fleetops3")
    services_fleetops.complete_licence_check(engine, "r8fleetops3", "boss")
    make_vehicle_service_record(engine, "r8fleetops4")
    engine.transition("vehicle_service_record", "r8fleetops4", "serviced", "boss")
    services_fleetops.close_vehicle_service(engine, "r8fleetops4", "boss")


def test_fleetops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_fleetops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "fleetops", "2027-12-31")
    assert book["vehicles_passed"] == 1
    assert book["fuel_cost_cents"] == 6840
    assert book["licences_checked"] == 1
    assert book["vehicle_service_cost_cents"] == 42000


def test_fleetops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_fleetops(seeded_engine)
    result = checks.run_checks(store, "2027-12-31")
    failing = {c["check"] for c in result["checks"] if c["status"] == "fail"}
    assert "passed_vehicle_defects_open" not in failing
    assert "posted_fuel_log_empty" not in failing
    assert "checked_licence_invalid" not in failing
    assert "closed_vehicle_service_dates_unordered" not in failing
    store.execute("UPDATE vehicle_inspection SET defect_count = 2 WHERE id = 'r8fleetops1'")
    result = checks.run_checks(store, "2027-12-31")
    failing = {c["check"] for c in result["checks"] if c["status"] == "fail"}
    assert "passed_vehicle_defects_open" in failing


def test_fleetops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(seeded_engine, make_vehicle_inspection, "r8fleetops1", "vehicle_inspection")
    assert_duplicate(seeded_engine, make_fuel_log, "r8fleetops2", "fuel_log")
    assert_duplicate(
        seeded_engine, make_driver_licence_check, "r8fleetops3", "driver_licence_check"
    )
    assert_duplicate(
        seeded_engine, make_vehicle_service_record, "r8fleetops4", "vehicle_service_record"
    )


def test_fleetops_cli_report(run_cli: RunCli) -> None:
    bootstrap_cli(run_cli)
    cli_site(run_cli)
    cli_seed_record(run_cli, "vehicle_inspection", "r8fleetops1")
    cli_seed_record(run_cli, "fuel_log", "r8fleetops2")
    cli_seed_record(run_cli, "driver_licence_check", "r8fleetops3")
    cli_seed_record(run_cli, "vehicle_service_record", "r8fleetops4")
    code, out, err = run_cli("--json", "report", "fleetops", "--as-of", "2027-12-31")
    assert code == 0, err
    book = json.loads(out)
    assert "vehicles_passed" in book
    assert "fuel_cost_cents" in book
    assert "licences_checked" in book
    assert "vehicle_service_cost_cents" in book
