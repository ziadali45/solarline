"""Returns books and drift checks over shipments and assessments."""

from solarline import checks, reports
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import create, make_claim_assessment, make_rma_shipment, make_warranty


def _seed(engine: Engine) -> None:
    make_warranty(engine, starts_on="2027-02-12", expires_on="2052-02-12")
    create(
        engine,
        "rma",
        "rma1",
        warranty_id="w1",
        fault_summary="Cracked",
        raised_on="2027-04-01",
        claim_value_cents="100.00",
    )
    make_rma_shipment(engine)
    make_claim_assessment(engine)
    engine.transition("claim_assessment", "ca1", "issued", "boss")


def test_logistics_book_counts_lanes(seeded_engine: Engine, store: Store) -> None:
    _seed(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "rma-logistics", "2027-04-06")
    assert book["by_lane"][0]["freight_cents"] == 4500
    assert book["delivery_rate_bp"] is None
    assert book["overdue_in_transit"] == []


def test_claim_decision_book_cover_rate(seeded_engine: Engine, store: Store) -> None:
    _seed(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "claim-decisions", "2027-04-06")
    assert book["cover_rate_bp"] == 10000
    assert book["by_decision"][0]["assessed_cents"] == 10000


def test_assessment_over_cover_drift(seeded_engine: Engine, store: Store) -> None:
    _seed(seeded_engine)
    store.execute("UPDATE claim_assessment SET assessed_value_cents = 99999999")
    result = checks.run_checks(store, "2027-04-06")
    failing = {c["check"] for c in result["checks"] if c["status"] == "fail"}
    assert "assessment_over_cover_limit" in failing


def test_overdue_shipment_drift(seeded_engine: Engine, store: Store) -> None:
    _seed(seeded_engine)
    seeded_engine.transition("rma_shipment", "ship1", "in_transit", "boss")
    result = checks.run_checks(store, "2027-05-01")
    failing = {c["check"] for c in result["checks"] if c["status"] == "fail"}
    assert "shipment_overdue_in_transit" in failing
