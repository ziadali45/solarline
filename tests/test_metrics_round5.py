"""Community and charging gauges count live work only."""

from solarline import observability, services_charging
from solarline.catalog import build_catalog
from solarline.engine import Engine
from solarline.store import Store
from tests import conftest as makers


def test_round5_gauges(seeded_engine: Engine, store: Store) -> None:
    makers.seed_allocated_community(seeded_engine)
    makers.make_charge_point(seeded_engine)
    services_charging.activate_charge_point(seeded_engine, "cp1", "boss")
    makers.make_charging_session(seeded_engine)
    values = observability.metrics(store, build_catalog())
    assert values["active_communities"] == 1
    assert values["open_member_bills"] == 1
    assert values["faulted_charge_points"] == 0
    assert values["open_charging_sessions"] == 1
    assert values["records_by_entity"]["member_bill"] == 1
    assert values["records_by_entity"]["charging_session"] == 1
    text = observability.render_prometheus(values)
    assert "solarline_active_communities 1" in text
    assert "solarline_open_member_bills 1" in text
    assert "solarline_open_charging_sessions 1" in text
    assert 'solarline_records{entity="charge_point"} 1' in text


def test_round5_gauges_empty(store: Store) -> None:
    values = observability.metrics(store, build_catalog())
    assert values["active_communities"] == 0
    assert values["open_member_bills"] == 0
    assert values["faulted_charge_points"] == 0
    assert values["open_charging_sessions"] == 0
