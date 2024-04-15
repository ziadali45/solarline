"""Metrics gauges cover CRM, tariff and asset queues."""

from solarline import observability
from solarline.engine import Engine
from solarline.store import Store
from tests import conftest as makers


def test_metrics_round4_gauges(seeded_engine: Engine, store: Store) -> None:
    makers.make_lead(seeded_engine)
    makers.make_opportunity(seeded_engine)
    values = observability.metrics(store, seeded_engine.catalog)
    assert values["new_leads"] == 1
    assert values["open_opportunities"] == 1
    assert values["active_tariff_plans"] == 0
    assert values["failed_components"] == 0
    assert values["open_commitments"] == 0
    text = observability.render_prometheus(values)
    assert "solarline_new_leads 1" in text
    assert "solarline_open_opportunities 1" in text
