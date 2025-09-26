"""Energy trading book, checks and CLI assert outcomes."""

import json

from solarline import checks, reports, services_trading
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_duplicate,
    bootstrap_cli,
    cli_seed_record,
    cli_site,
    make_capacity_bid,
    make_guarantee_of_origin,
    make_imbalance_settlement,
    make_power_purchase_agreement,
)


def _seed_trading(engine: Engine) -> None:
    make_power_purchase_agreement(engine, "r8trading1")
    engine.transition("power_purchase_agreement", "r8trading1", "signed", "boss")
    services_trading.activate_ppa(engine, "r8trading1", "boss")
    make_imbalance_settlement(engine, "r8trading2")
    engine.transition("imbalance_settlement", "r8trading2", "calculated", "boss")
    services_trading.settle_imbalance(engine, "r8trading2", "boss")
    make_guarantee_of_origin(engine, "r8trading3")
    services_trading.issue_guarantee_of_origin(engine, "r8trading3", "boss")
    make_capacity_bid(engine, "r8trading4")
    services_trading.submit_capacity_bid(engine, "r8trading4", "boss")


def test_trading_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_trading(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "trading", "2027-12-31")
    assert book["ppa_annual_mwh"] == 4200
    assert book["imbalance_charge_cents"] == 125000
    assert book["guarantee_mwh_issued"] == 1200
    assert book["capacity_bid_kw"] == 500


def test_trading_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_trading(seeded_engine)
    result = checks.run_checks(store, "2027-12-31")
    failing = {c["check"] for c in result["checks"] if c["status"] == "fail"}
    assert "active_ppa_unordered_dates" not in failing
    assert "settled_imbalance_implausible" not in failing
    assert "issued_guarantee_unordered_dates" not in failing
    assert "submitted_capacity_bid_over_available" not in failing
    store.execute(
        "UPDATE power_purchase_agreement SET ends_on = 2027-01-01 WHERE id = 'r8trading1'"
    )
    result = checks.run_checks(store, "2027-12-31")
    failing = {c["check"] for c in result["checks"] if c["status"] == "fail"}
    assert "active_ppa_unordered_dates" in failing


def test_trading_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(
        seeded_engine, make_power_purchase_agreement, "r8trading1", "power_purchase_agreement"
    )
    assert_duplicate(seeded_engine, make_imbalance_settlement, "r8trading2", "imbalance_settlement")
    assert_duplicate(seeded_engine, make_guarantee_of_origin, "r8trading3", "guarantee_of_origin")
    assert_duplicate(seeded_engine, make_capacity_bid, "r8trading4", "capacity_bid")


def test_trading_cli_report(run_cli: RunCli) -> None:
    bootstrap_cli(run_cli)
    cli_site(run_cli)
    cli_seed_record(run_cli, "power_purchase_agreement", "r8trading1")
    cli_seed_record(run_cli, "imbalance_settlement", "r8trading2")
    cli_seed_record(run_cli, "guarantee_of_origin", "r8trading3")
    cli_seed_record(run_cli, "capacity_bid", "r8trading4")
    code, out, err = run_cli("--json", "report", "trading", "--as-of", "2027-12-31")
    assert code == 0, err
    book = json.loads(out)
    assert "ppa_annual_mwh" in book
    assert "imbalance_charge_cents" in book
    assert "guarantee_mwh_issued" in book
    assert "capacity_bid_kw" in book
