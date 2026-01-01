"""Dispatch execution guards and the dispatch book."""

from solarline import reports, services_dispatch
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import assert_refusal, seed_active_dispatch


def _active(engine: Engine) -> None:
    seed_active_dispatch(engine)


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
    with assert_refusal("reserve_floor_breach"):
        _execute(seeded_engine, ending=1000)


def test_cycle_budget_refused(seeded_engine: Engine) -> None:
    _active(seeded_engine)
    _execute(seeded_engine)
    with assert_refusal("cycle_budget_exhausted"):
        _execute(seeded_engine, event_id="de2")


def test_suspended_schedule_refused(seeded_engine: Engine) -> None:
    _active(seeded_engine)
    services_dispatch.suspend_schedule(seeded_engine, "ds1", "boss")
    with assert_refusal("schedule_not_active"):
        _execute(seeded_engine)
