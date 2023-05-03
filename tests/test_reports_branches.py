"""Report branches: populated books, unknown ratios, diary kinds."""

from solarline import reports
from solarline.catalog import build_catalog
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import create, make_project, make_quote


def test_capacity_and_pipeline_populated(seeded_engine: Engine, store: Store) -> None:
    engine = seeded_engine
    make_quote(engine)
    make_project(engine)
    capacity = reports.capacity_book(store)
    assert capacity["project_w"] == 10000
    pipeline = reports.pipeline(store, build_catalog())
    assert pipeline["quote"] == {"draft": 1}
    assert pipeline["project"] == {"planned": 1}


def test_faults_and_warranties_books(seeded_engine: Engine, store: Store) -> None:
    engine = seeded_engine
    create(
        engine,
        "fault_ticket",
        "f1",
        site_id="site1",
        category="inverter",
        severity="major",
        reported_on="2027-03-01",
        due_on="2027-03-03",
        summary="Fan alarm",
        lost_yield_wh="0",
    )
    create(
        engine,
        "warranty",
        "w1",
        site_id="site1",
        component="panel",
        manufacturer="Helios",
        starts_on="2027-01-01",
        expires_on="2027-06-01",
        cover_limit_cents="100.00",
    )
    faults = reports.fault_book(store, "2027-03-10")
    assert faults["by_severity"][0]["open_tickets"] == 1
    assert faults["by_severity"][0]["overdue"] == 1
    warranties = reports.warranty_book(store, "2027-03-10")
    assert warranties["by_component"][0]["warranties"] == 1


def test_diary_collects_due_kinds(seeded_engine: Engine, store: Store) -> None:
    engine = seeded_engine
    create(engine, "task", "t1", title="Call", due_on="2027-02-01", priority="low")
    create(
        engine,
        "invoice",
        "inv1",
        customer_id="acme",
        number="INV-1",
        subtotal_cents="10.00",
        tax_bp="0",
        total_cents="10.00",
        issued_on="2027-01-01",
        due_on="2027-02-02",
    )
    engine.transition("invoice", "inv1", "issued", "boss")
    diary = reports.diary(store, "2027-02-15")
    kinds = {item["entity"] for item in diary["items"]}
    assert kinds == {"task", "invoice"}


def test_ageing_buckets_populated(seeded_engine: Engine, store: Store) -> None:
    engine = seeded_engine
    create(
        engine,
        "invoice",
        "inv1",
        customer_id="acme",
        number="INV-1",
        subtotal_cents="10.00",
        tax_bp="0",
        total_cents="10.00",
        issued_on="2027-01-01",
        due_on="2027-01-31",
    )
    engine.transition("invoice", "inv1", "issued", "boss")
    ageing = reports.ageing_book(store, "2027-03-15")
    assert sum(b["total_cents"] for b in ageing["buckets"].values()) == 1000
