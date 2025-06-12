"""Access book, checks and invariants assert outcomes."""

import pytest

from solarline import checks, errors, reports, services_access
from solarline.engine import Engine
from solarline.store import Store
from tests import conftest as makers


def _seed_access(engine: Engine) -> None:
    makers.make_access_track(engine)
    engine.transition("access_track", "track1", "built", "boss")
    services_access.open_access_track(engine, "track1", "boss")
    makers.make_laydown_area(engine)
    engine.transition("laydown_area", "lay1", "available", "boss")
    makers.make_traffic_management_plan(engine)
    engine.transition("traffic_management_plan", "tmp1", "approved", "boss")
    services_access.book_delivery(
        engine, "del1", "site1", "PanelWorks", "2027-09-10", 32000, "MOD-114", "boss"
    )
    makers.make_abnormal_load(engine)
    engine.transition("abnormal_load", "abn1", "approved", "boss")
    services_access.move_abnormal_load(engine, "abn1", "boss")


def test_access_book_capacity_and_movements(seeded_engine: Engine, store: Store) -> None:
    _seed_access(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "access", "2027-09-01")
    assert book["tracks_by_surface"][0]["max_load_rating_kg"] == 44000
    assert book["laydown_used_bp"] == 4000
    assert book["upcoming_movements"][0]["movements"] == 1
    assert book["abnormal_loads_moved"] == 1
    assert book["heaviest_load_kg"] == 68000
    assert book["traffic_plans_approved"] == 1


def test_access_checks_catch_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_access(seeded_engine)
    store.execute("UPDATE laydown_area SET used_m2 = 99999 WHERE id = 'lay1'")
    result = checks.run_checks(store, "2027-09-01")
    failing = {c["check"] for c in result["checks"] if c["status"] == "fail"}
    assert "laydown_used_over_capacity" in failing


def test_access_invariants_refuse_duplicates(seeded_engine: Engine) -> None:
    makers.make_access_track(seeded_engine)
    with pytest.raises(errors.RefusalError) as caught:
        makers.make_access_track(seeded_engine, "track2")
    assert caught.value.code == "duplicate_access_track"
    makers.make_traffic_management_plan(seeded_engine)
    seeded_engine.transition("traffic_management_plan", "tmp1", "approved", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        makers.make_traffic_management_plan(seeded_engine, "tmp2")
    assert caught.value.code == "duplicate_traffic_plan"
