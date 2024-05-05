"""Diagnostics backlog covers CRM, tariff and asset queues."""

from solarline import diagnostics, services_tariff
from solarline.engine import Engine
from solarline.store import Store
from tests import conftest as makers


def test_backlog_counts_round4_queues(seeded_engine: Engine, store: Store) -> None:
    makers.make_lead(seeded_engine)
    makers.make_opportunity(seeded_engine)
    makers.make_sales_activity(seeded_engine)
    makers.make_campaign(seeded_engine)
    seeded_engine.transition("campaign", "camp1", "running", "boss")
    makers.make_tariff_plan(seeded_engine)
    makers.make_tariff_period(seeded_engine)
    seeded_engine.transition("tariff_period", "per1", "active", "boss")
    services_tariff.activate_plan(seeded_engine, "plan1", "boss")
    makers.make_installed_asset(seeded_engine)
    makers.make_asset_component(seeded_engine)
    seeded_engine.transition("asset_component", "comp1", "failed", "boss")
    backlog = diagnostics.backlog(store, "2027-06-01")
    assert backlog["new_leads"] == 1
    assert backlog["overdue_activities"] == 1
    assert backlog["open_opportunities"] == 1
    assert backlog["running_campaigns"] == 1
    assert backlog["active_tariff_plans"] == 1
    assert backlog["expiring_tariff_plans"] == 0
    assert backlog["failed_components"] == 1
    assert backlog["transfers_in_transit"] == 0


def test_backlog_empty_queues_zero(seeded_engine: Engine, store: Store) -> None:
    backlog = diagnostics.backlog(store, "2027-06-01")
    assert backlog["new_leads"] == 0
    assert backlog["open_commitments"] == 0
