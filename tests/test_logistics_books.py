"""Logistics and freight book, checks and CLI assert outcomes."""

import json

import pytest

from solarline import checks, errors, reports
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    bootstrap_cli,
    cli_seed_record,
    cli_site,
    make_customs_entry,
    make_freight_invoice,
    make_route_survey,
    make_shipment_plan,
)


def _seed_logistics(engine: Engine) -> None:
    make_shipment_plan(engine, "r8logistics1")
    from solarline import services_logistics

    services_logistics.book_shipment(engine, "r8logistics1", "boss")
    make_customs_entry(engine, "r8logistics2")
    from solarline import services_logistics

    services_logistics.clear_customs_entry(engine, "r8logistics2", "boss")
    make_freight_invoice(engine, "r8logistics3")
    engine.transition("freight_invoice", "r8logistics3", "checked", "boss")
    from solarline import services_logistics

    services_logistics.approve_freight_invoice(engine, "r8logistics3", "boss")
    make_route_survey(engine, "r8logistics4")
    engine.transition("route_survey", "r8logistics4", "surveyed", "boss")
    from solarline import services_logistics

    services_logistics.approve_route_survey(engine, "r8logistics4", "boss")


def test_logistics_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_logistics(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "logistics", "2027-12-31")
    assert book["pallets_planned"] == 42
    assert book["customs_duty_cents"] == 1240000
    assert book["freight_approved_cents"] == 840000
    assert book["routes_approved"] == 1


def test_logistics_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_logistics(seeded_engine)
    result = checks.run_checks(store, "2027-12-31")
    failing = {c["check"] for c in result["checks"] if c["status"] == "fail"}
    assert "booked_shipment_over_capacity" not in failing
    assert "cleared_customs_duty_over_value" not in failing
    assert "approved_freight_over_quote" not in failing
    assert "approved_route_over_bridge" not in failing
    store.execute("UPDATE shipment_plan SET pallet_count = 90 WHERE id = 'r8logistics1'")
    result = checks.run_checks(store, "2027-12-31")
    failing = {c["check"] for c in result["checks"] if c["status"] == "fail"}
    assert "booked_shipment_over_capacity" in failing


def test_logistics_duplicate_refused(seeded_engine: Engine) -> None:
    make_shipment_plan(seeded_engine, "r8logistics1")
    with pytest.raises(errors.RefusalError) as caught:
        make_shipment_plan(seeded_engine, "r8logistics1dup")
    assert caught.value.code == "duplicate_shipment_plan"
    make_customs_entry(seeded_engine, "r8logistics2")
    with pytest.raises(errors.RefusalError) as caught:
        make_customs_entry(seeded_engine, "r8logistics2dup")
    assert caught.value.code == "duplicate_customs_entry"
    make_freight_invoice(seeded_engine, "r8logistics3")
    with pytest.raises(errors.RefusalError) as caught:
        make_freight_invoice(seeded_engine, "r8logistics3dup")
    assert caught.value.code == "duplicate_freight_invoice"
    make_route_survey(seeded_engine, "r8logistics4")
    with pytest.raises(errors.RefusalError) as caught:
        make_route_survey(seeded_engine, "r8logistics4dup")
    assert caught.value.code == "duplicate_route_survey"


def test_logistics_cli_report(run_cli: RunCli) -> None:
    bootstrap_cli(run_cli)
    cli_site(run_cli)
    cli_seed_record(run_cli, "shipment_plan", "r8logistics1")
    cli_seed_record(run_cli, "customs_entry", "r8logistics2")
    cli_seed_record(run_cli, "freight_invoice", "r8logistics3")
    cli_seed_record(run_cli, "route_survey", "r8logistics4")
    code, out, err = run_cli("--json", "report", "logistics", "--as-of", "2027-12-31")
    assert code == 0, err
    book = json.loads(out)
    assert "pallets_planned" in book
    assert "customs_duty_cents" in book
    assert "freight_approved_cents" in book
    assert "routes_approved" in book
