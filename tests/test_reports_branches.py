"""Report branches: populated books, unknown ratios, diary kinds."""

from solarline import reports
from solarline.catalog import build_catalog
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    create,
    make_fault_ticket,
    make_invoice,
    make_project,
    make_quote,
    make_task,
    make_warranty,
)


def test_capacity_and_pipeline_populated(seeded_engine: Engine, store: Store) -> None:
    make_quote(seeded_engine)
    make_project(seeded_engine)
    capacity = reports.capacity_book(store)
    assert capacity["project_w"] == 10000
    pipeline = reports.pipeline(store, build_catalog())
    assert pipeline["quote"] == {"draft": 1}
    assert pipeline["project"] == {"planned": 1}


def test_faults_and_warranties_books(seeded_engine: Engine, store: Store) -> None:
    make_fault_ticket(
        seeded_engine,
        "f1",
        reported_on="2027-03-01",
        due_on="2027-03-03",
        summary="Fan alarm",
        lost_yield_wh="0",
    )
    make_warranty(seeded_engine, "w1", starts_on="2027-01-01", expires_on="2027-06-01")
    faults = reports.fault_book(store, "2027-03-10")
    assert faults["by_severity"][0]["open_tickets"] == 1
    assert faults["by_severity"][0]["overdue"] == 1
    warranties = reports.warranty_book(store, "2027-03-10")
    assert warranties["by_component"][0]["warranties"] == 1


def test_diary_collects_due_kinds(seeded_engine: Engine, store: Store) -> None:
    make_task(seeded_engine, "t1", title="Call", due_on="2027-02-01", priority="low")
    make_invoice(
        seeded_engine,
        "inv1",
        number="INV-1",
        subtotal_cents="10.00",
        tax_bp="0",
        total_cents="10.00",
        issued_on="2027-01-01",
        due_on="2027-02-02",
    )
    seeded_engine.transition("invoice", "inv1", "issued", "boss")
    diary = reports.diary(store, "2027-02-15")
    kinds = {item["entity"] for item in diary["items"]}
    assert kinds == {"task", "invoice"}


def test_ageing_buckets_populated(seeded_engine: Engine, store: Store) -> None:
    make_invoice(
        seeded_engine,
        "inv1",
        number="INV-1",
        subtotal_cents="10.00",
        tax_bp="0",
        total_cents="10.00",
        issued_on="2027-01-01",
        due_on="2027-01-31",
    )
    seeded_engine.transition("invoice", "inv1", "issued", "boss")
    ageing = reports.ageing_book(store, "2027-03-15")
    assert sum(b["total_cents"] for b in ageing["buckets"].values()) == 1000


def test_diary_collects_contract_and_safety_items(seeded_engine: Engine, store: Store) -> None:
    from tests.test_contracts import make_contract

    make_contract(seeded_engine)
    seeded_engine.transition("service_contract", "sc1", "active", "boss")
    create(
        seeded_engine,
        "training_record",
        "tr1",
        staff_id="boss",
        course="first_aid",
        completed_on="2026-03-01",
        expires_on="2027-03-01",
        provider="MedSafe",
        passed="true",
    )
    seeded_engine.transition("training_record", "tr1", "verified", "boss")
    book = reports.diary(store, "2028-03-01")
    items = book["items"]
    assert isinstance(items, list)
    kinds = {str(item["entity"]) for item in items}
    assert {"service_contract", "training_record"} <= kinds
