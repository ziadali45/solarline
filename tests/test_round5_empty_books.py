"""Empty round-five books report unknowns as None, never zero ratios."""

from solarline import reports
from solarline.engine import Engine
from solarline.store import Store


def test_empty_community_book(seeded_engine: Engine, store: Store) -> None:
    book = reports.run_report(store, seeded_engine.catalog, "communities", "2027-04-20")
    assert book["communities"] == []
    assert book["community_count"] == 0
    assert book["active_communities"] == 0
    assert book["capacity_w"] == 0


def test_empty_allocation_book(seeded_engine: Engine, store: Store) -> None:
    book = reports.run_report(store, seeded_engine.catalog, "allocations", "2027-04-20")
    assert book["periods"] == []
    assert book["open_bills"] == 0
    assert book["open_cents"] == 0
    assert book["overdue_bills"] == []


def test_empty_charging_book_availability_unknown(seeded_engine: Engine, store: Store) -> None:
    book = reports.run_report(store, seeded_engine.catalog, "charging", "2027-04-20")
    assert book["charge_points"] == []
    assert book["point_count"] == 0
    assert book["availability_bp"] is None
    assert book["open_sessions"] == []


def test_empty_roaming_book(seeded_engine: Engine, store: Store) -> None:
    book = reports.run_report(store, seeded_engine.catalog, "roaming", "2027-04-20")
    assert book["partners"] == []
    assert book["partner_count"] == 0
    assert book["active_partners"] == 0
    assert book["expired_but_active_tariffs"] == []


def test_diary_without_round5_items(seeded_engine: Engine, store: Store) -> None:
    book = reports.run_report(store, seeded_engine.catalog, "diary", "2027-04-20")
    entities = {row["entity"] for row in book["items"]}
    assert "member_bill" not in entities
    assert "charging_tariff" not in entities
    assert "allocation_period" not in entities
