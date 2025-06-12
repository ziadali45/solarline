"""Access workflows: movement limits, escorts and capacity."""

import pytest

from solarline import errors, services_access
from solarline.engine import Engine
from tests.conftest import (
    make_abnormal_load,
    make_access_track,
    make_laydown_area,
    make_traffic_management_plan,
)


def _approved_plan(engine: Engine, movements: str = "24") -> None:
    make_traffic_management_plan(engine, max_movements_per_day=movements)
    engine.transition("traffic_management_plan", "tmp1", "approved", "boss")


def test_book_delivery_inside_plan_limits(seeded_engine: Engine) -> None:
    with pytest.raises(errors.RefusalError) as caught:
        services_access.book_delivery(
            seeded_engine, "del1", "site1", "PanelWorks", "2027-09-10", 32000, "MOD-114", "boss"
        )
    assert caught.value.code == "no_traffic_plan"
    _approved_plan(seeded_engine)
    booked = services_access.book_delivery(
        seeded_engine, "del1", "site1", "PanelWorks", "2027-09-10", 32000, "MOD-114", "boss"
    )
    assert booked["state"] == "booked"
    assert booked["vehicle_kg"] == 32000


def test_book_delivery_mass_and_movement_caps(seeded_engine: Engine) -> None:
    _approved_plan(seeded_engine, movements="1")
    with pytest.raises(errors.RefusalError) as caught:
        services_access.book_delivery(
            seeded_engine, "del1", "site1", "HeavyHaul", "2027-09-10", 52000, "TX-9", "boss"
        )
    assert caught.value.code == "vehicle_over_plan_mass"
    services_access.book_delivery(
        seeded_engine, "del1", "site1", "PanelWorks", "2027-09-10", 32000, "MOD-114", "boss"
    )
    with pytest.raises(errors.RefusalError) as caught:
        services_access.book_delivery(
            seeded_engine, "del2", "site1", "CableCo", "2027-09-10", 12000, "CAB-2", "boss"
        )
    assert caught.value.code == "movement_limit_reached"
    other_day = services_access.book_delivery(
        seeded_engine, "del2", "site1", "CableCo", "2027-09-11", 12000, "CAB-2", "boss"
    )
    assert other_day["booked_on"] == "2027-09-11"


def test_move_abnormal_load_needs_escort_and_track(seeded_engine: Engine) -> None:
    make_abnormal_load(seeded_engine)
    seeded_engine.transition("abnormal_load", "abn1", "approved", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        services_access.move_abnormal_load(seeded_engine, "abn1", "boss")
    assert caught.value.code == "no_rated_track"
    make_access_track(seeded_engine)
    seeded_engine.transition("access_track", "track1", "built", "boss")
    moved = services_access.move_abnormal_load(seeded_engine, "abn1", "boss")
    assert moved["state"] == "moved"


def test_laydown_use_capacity_gate(seeded_engine: Engine) -> None:
    make_laydown_area(seeded_engine)
    seeded_engine.transition("laydown_area", "lay1", "available", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        services_access.record_laydown_use(seeded_engine, "lay1", 6001, "boss")
    assert caught.value.code == "laydown_over_capacity"
    updated = services_access.record_laydown_use(seeded_engine, "lay1", 3000, "boss")
    assert updated["used_m2"] == 3000
    full = services_access.record_laydown_use(seeded_engine, "lay1", 6000, "boss")
    assert full["state"] == "full"


def test_open_access_track_needs_rating(seeded_engine: Engine) -> None:
    make_access_track(seeded_engine, load_rating_kg="0")
    seeded_engine.transition("access_track", "track1", "built", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        services_access.open_access_track(seeded_engine, "track1", "boss")
    assert caught.value.code == "track_unrated"
    make_access_track(seeded_engine, "track2", name="East access")
    seeded_engine.transition("access_track", "track2", "built", "boss")
    assert services_access.open_access_track(seeded_engine, "track2", "boss")["state"] == "in_use"
