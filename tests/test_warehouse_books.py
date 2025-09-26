"""Warehouse and stores book, checks and CLI assert outcomes."""

import json

from solarline import checks, reports, services_warehouse
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_duplicate,
    bootstrap_cli,
    cli_seed_record,
    cli_site,
    make_cycle_count,
    make_goods_issue,
    make_pallet_record,
    make_warehouse_location,
)


def _seed_warehouse(engine: Engine) -> None:
    make_warehouse_location(engine, "r8warehouse1")
    services_warehouse.mark_location_full(engine, "r8warehouse1", "boss")
    make_cycle_count(engine, "r8warehouse2")
    engine.transition("cycle_count", "r8warehouse2", "counted", "boss")
    services_warehouse.reconcile_cycle_count(engine, "r8warehouse2", "boss")
    make_pallet_record(engine, "r8warehouse3")
    services_warehouse.pick_pallet(engine, "r8warehouse3", "boss")
    make_goods_issue(engine, "r8warehouse4")
    services_warehouse.issue_goods(engine, "r8warehouse4", "boss")


def test_warehouse_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_warehouse(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "warehouse", "2027-12-31")
    assert book["warehouse_pallets_used"] == 24
    assert book["cycle_counts_reconciled"] == 1
    assert book["pallets_stored"] == 0
    assert book["goods_issued_units"] == 25


def test_warehouse_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_warehouse(seeded_engine)
    result = checks.run_checks(store, "2027-12-31")
    failing = {c["check"] for c in result["checks"] if c["status"] == "fail"}
    assert "full_location_below_capacity" not in failing
    assert "reconciled_cycle_count_variance" not in failing
    assert "picked_pallet_overweight" not in failing
    assert "issued_goods_over_stock" not in failing
    store.execute("UPDATE warehouse_location SET used_pallets = 9 WHERE id = 'r8warehouse1'")
    result = checks.run_checks(store, "2027-12-31")
    failing = {c["check"] for c in result["checks"] if c["status"] == "fail"}
    assert "full_location_below_capacity" in failing


def test_warehouse_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(seeded_engine, make_warehouse_location, "r8warehouse1", "warehouse_location")
    assert_duplicate(seeded_engine, make_cycle_count, "r8warehouse2", "cycle_count")
    assert_duplicate(seeded_engine, make_pallet_record, "r8warehouse3", "pallet_record")
    assert_duplicate(seeded_engine, make_goods_issue, "r8warehouse4", "goods_issue")


def test_warehouse_cli_report(run_cli: RunCli) -> None:
    bootstrap_cli(run_cli)
    cli_site(run_cli)
    cli_seed_record(run_cli, "warehouse_location", "r8warehouse1")
    cli_seed_record(run_cli, "cycle_count", "r8warehouse2")
    cli_seed_record(run_cli, "pallet_record", "r8warehouse3")
    cli_seed_record(run_cli, "goods_issue", "r8warehouse4")
    code, out, err = run_cli("--json", "report", "warehouse", "--as-of", "2027-12-31")
    assert code == 0, err
    book = json.loads(out)
    assert "warehouse_pallets_used" in book
    assert "cycle_counts_reconciled" in book
    assert "pallets_stored" in book
    assert "goods_issued_units" in book
