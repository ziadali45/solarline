"""Dispatch execution guards and the dispatch book."""

import pytest

from solarline import reports, services_dispatch
from solarline.engine import Engine
from solarline.errors import RefusalError
from solarline.store import Store
from tests.conftest import make_battery, make_dispatch_schedule


def _active(engine: Engine) -> None:
    make_battery(engine)
    make_dispatch_schedule(engine)
    engine.transition("dispatch_schedule", "ds1", "active", "boss")


def _execute(engine: Engine, event_id: str = "de1", ending: int = 2000) -> object:
    return services_dispatch.execute_dispatch(
        engine,
        "ds1",
        event_id,
        "2027-04-02",
        "discharge",
        8000,
        5000,
        9000,
        ending,
        1200,
        "evening_peak",
        "boss",
    )


def test_execute_dispatch_happy_path(seeded_engine: Engine, store: Store) -> None:
    _active(seeded_engine)
    event = _execute(seeded_engine)
    assert event["state"] == "executed"  # type: ignore[index]
    book = reports.run_report(store, seeded_engine.catalog, "dispatch", "2027-04-06")
    assert book["by_direction"][0]["energy_wh"] == 8000
    assert book["execution_rate_bp"] == 10000


def test_reserve_floor_breach_refused(seeded_engine: Engine) -> None:
    _active(seeded_engine)
    with pytest.raises(RefusalError) as caught:
        _execute(seeded_engine, ending=1000)
    assert caught.value.code == "reserve_floor_breach"


def test_cycle_budget_refused(seeded_engine: Engine) -> None:
    _active(seeded_engine)
    _execute(seeded_engine)
    with pytest.raises(RefusalError) as caught:
        _execute(seeded_engine, event_id="de2")
    assert caught.value.code == "cycle_budget_exhausted"


def test_suspended_schedule_refused(seeded_engine: Engine) -> None:
    _active(seeded_engine)
    services_dispatch.suspend_schedule(seeded_engine, "ds1", "boss")
    with pytest.raises(RefusalError) as caught:
        _execute(seeded_engine)
    assert caught.value.code == "schedule_not_active"
