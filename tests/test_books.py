"""Ageing, export, maintenance and asset books."""

from solarline import reports
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import make_maintenance_plan, make_meter_reading


def test_ageing_buckets(seeded_engine: Engine, store: Store) -> None:
    for index, due in enumerate(["2027-01-01", "2026-11-01", "2027-06-01"]):
        seeded_engine.create(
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
        seeded_engine.transition("invoice", f"inv{index}", "issued", "boss")
    book = reports.ageing_book(store, "2027-01-15")
    buckets = book["buckets"]
    assert isinstance(buckets, dict)
    assert buckets["0_30"]["total_cents"] == 10000
    assert buckets["61_90"]["invoices"] == 1
    assert buckets["not_due"]["invoices"] == 1


def test_export_revenue(seeded_engine: Engine, store: Store) -> None:
    make_meter_reading(seeded_engine, "mr1", channel="export", energy_wh="15000000")
    book = reports.export_book(store, 8)
    assert book["total_export_wh"] == 15000000
    assert book["total_revenue_cents"] == 120000


def test_maintenance_and_asset_books(seeded_engine: Engine, store: Store) -> None:
    make_maintenance_plan(seeded_engine, "mp1", next_due_on="2027-01-01")
    book = reports.maintenance_book(store, "2027-01-15")
    plans = book["plans_by_kind"]
    assert isinstance(plans, list)
    assert plans[0]["due"] == 1
    assets = reports.asset_book(store)
    assert assets["assets"] == []


def test_spec_book_matches_aggregate_book(seeded_engine: Engine, store: Store) -> None:
    from solarline.reports_common import aggregate_book, spec_book

    make_meter_reading(seeded_engine, "mr1", channel="export", energy_wh="15000000")
    compact = spec_book(
        store,
        "2027-12-31",
        "export_wh meter_reading sum:energy_wh recorded,verified",
        "readings meter_reading count recorded",
    )
    literal = aggregate_book(
        store,
        "2027-12-31",
        (
            (
                "export_wh",
                "meter_reading",
                "COALESCE(SUM(energy_wh), 0)",
                "state IN ('recorded','verified')",
            ),
            ("readings", "meter_reading", "COUNT(*)", "state = 'recorded'"),
        ),
    )
    assert compact == literal


def test_spec_book_refuses_unknown_measure(store: Store) -> None:
    import pytest

    from solarline.reports_common import spec_book

    with pytest.raises(ValueError, match="unknown book measure"):
        spec_book(store, "2027-12-31", "x meter_reading avg:energy_wh recorded")
