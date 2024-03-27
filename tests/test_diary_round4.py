"""Diary picks up CRM and tariff deadlines alongside operations."""

from solarline import reports
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    make_campaign,
    make_lead,
    make_opportunity,
    make_sales_activity,
    make_tariff_period,
    make_tariff_plan,
)


def _diary_entities(store: Store, engine: Engine, as_of: str) -> set[str]:
    book = reports.run_report(store, engine.catalog, "diary", as_of)
    items = book["items"]
    assert isinstance(items, list)
    return {str(item["entity"]) for item in items}


def test_diary_includes_lead_and_activity(seeded_engine: Engine, store: Store) -> None:
    make_lead(seeded_engine)
    make_opportunity(seeded_engine)
    make_sales_activity(seeded_engine)
    entities = _diary_entities(store, seeded_engine, "2027-02-01")
    assert "lead" in entities
    assert "sales_activity" in entities


def test_diary_includes_running_campaign_end(seeded_engine: Engine, store: Store) -> None:
    make_campaign(seeded_engine)
    seeded_engine.transition("campaign", "camp1", "running", "boss")
    assert "campaign" in _diary_entities(store, seeded_engine, "2027-04-01")
    assert "campaign" not in _diary_entities(store, seeded_engine, "2027-03-01")


def test_diary_includes_expiring_tariff_plan(seeded_engine: Engine, store: Store) -> None:
    make_tariff_plan(seeded_engine)
    make_tariff_period(seeded_engine)
    seeded_engine.transition("tariff_period", "per1", "active", "boss")
    from solarline import services_tariff

    services_tariff.activate_plan(seeded_engine, "plan1", "boss")
    assert "tariff_plan" not in _diary_entities(store, seeded_engine, "2027-06-01")
    assert "tariff_plan" in _diary_entities(store, seeded_engine, "2028-01-15")
