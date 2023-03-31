"""Ageing, export, maintenance and asset books."""

from solarline import reports
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import seed_site


def test_ageing_buckets(engine: Engine, store: Store) -> None:
    seed_site(engine)
    for index, due in enumerate(["2027-01-01", "2026-11-01", "2027-06-01"]):
        engine.create(
            "invoice",
            f"inv{index}",
            {
                "customer_id": "acme",
                "number": f"INV-{index}",
                "subtotal_cents": "100.00",
                "tax_bp": "0",
                "total_cents": "100.00",
                "issued_on": "2026-12-01",
                "due_on": due,
            },
            "boss",
        )
        engine.transition("invoice", f"inv{index}", "issued", "boss")
    book = reports.ageing_book(store, "2027-01-15")
    buckets = book["buckets"]
    assert isinstance(buckets, dict)
    assert buckets["0_30"]["total_cents"] == 10000
    assert buckets["61_90"]["invoices"] == 1
    assert buckets["not_due"]["invoices"] == 1


def test_export_revenue(engine: Engine, store: Store) -> None:
    seed_site(engine)
    engine.create(
        "meter_reading",
        "mr1",
        {
            "site_id": "site1",
            "channel": "export",
            "reading_on": "2027-03-15",
            "energy_wh": "15000000",
            "quality": "measured",
        },
        "boss",
    )
    book = reports.export_book(store, 8)
    assert book["total_export_wh"] == 15000000
    assert book["total_revenue_cents"] == 120000


def test_maintenance_and_asset_books(engine: Engine, store: Store) -> None:
    seed_site(engine)
    engine.create(
        "maintenance_plan",
        "mp1",
        {
            "site_id": "site1",
            "kind": "cleaning",
            "interval_days": "180",
            "next_due_on": "2027-01-01",
            "visit_price_cents": "150.00",
        },
        "boss",
    )
    book = reports.maintenance_book(store, "2027-01-15")
    plans = book["plans_by_kind"]
    assert isinstance(plans, list)
    assert plans[0]["due"] == 1
    assets = reports.asset_book(store)
    assert assets["assets"] == []
