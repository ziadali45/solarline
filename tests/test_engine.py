"""Engine behaviour: pagination, updates, audit and seat enforcement."""

import pytest

from solarline import audit
from solarline.engine import Engine
from solarline.errors import InputError, PermissionDeniedError, RefusalError
from solarline.store import Store
from tests.conftest import create, make_admin


def test_list_pagination_exhaustive(seeded_engine: Engine) -> None:
    engine = seeded_engine
    for index in range(25):
        create(
            engine,
            "task",
            f"t{index:02d}",
            title=f"Task {index}",
            due_on="2027-01-15",
            priority="normal",
        )
    seen: list[str] = []
    offset = 0
    while True:
        page = engine.list("task", "boss", limit=10, offset=offset)
        if not page:
            break
        seen.extend(str(row["id"]) for row in page)
        offset += 10
    assert seen == [f"t{index:02d}" for index in range(25)]


def test_list_state_filter_and_bounds(seeded_engine: Engine) -> None:
    engine = seeded_engine
    create(engine, "task", "t1", title="One", due_on="2027-01-15", priority="low")
    create(engine, "task", "t2", title="Two", due_on="2027-01-15", priority="low")
    engine.transition("task", "t2", "done", "boss")
    assert [r["id"] for r in engine.list("task", "boss", state="open")] == ["t1"]
    with pytest.raises(InputError):
        engine.list("task", "boss", state="bogus")
    with pytest.raises(InputError):
        engine.list("task", "boss", offset=-1)


def test_update_unknown_and_readonly(seeded_engine: Engine) -> None:
    engine = seeded_engine
    with pytest.raises(InputError) as caught:
        engine.update("customer", "acme", {"bogus": "x"}, "boss")
    assert caught.value.code == "unknown_field"
    with pytest.raises(InputError):
        engine.update("customer", "acme", {}, "boss")
    row = engine.update("customer", "acme", {"phone": "555-0100"}, "boss")
    assert row["phone"] == "555-0100"


def test_create_missing_required(seeded_engine: Engine) -> None:
    with pytest.raises(InputError) as caught:
        seeded_engine.create("customer", "x1", {"name": "X"}, "boss")
    assert caught.value.code == "missing_field"


def test_audit_records_every_mutation(seeded_engine: Engine, store: Store) -> None:
    engine = seeded_engine
    engine.transition("customer", "acme", "active", "boss")
    engine.update("customer", "acme", {"phone": "555-0100"}, "boss")
    rows = audit.history(store, "customer", "acme", 10)
    actions = [row["action"] for row in rows]
    assert actions == ["update", "transition", "create"]
    assert all(row["actor"] == "boss" for row in rows)


def test_seat_enforcement_by_discipline(engine: Engine) -> None:
    make_admin(engine)
    create(
        engine,
        "staff",
        "eng",
        full_name="Eng",
        role="engineer",
        email="eng@example.com",
    )
    create(
        engine,
        "staff",
        "fin",
        full_name="Fin",
        role="finance",
        email="fin@example.com",
    )
    with pytest.raises(PermissionDeniedError):
        create(
            engine,
            "customer",
            "acme",
            actor="eng",
            name="Acme",
            kind="commercial",
            email="a@acme.example",
            credit_limit_cents="0",
        )
    with pytest.raises(PermissionDeniedError):
        create(
            engine,
            "panel_model",
            "p1",
            actor="fin",
            manufacturer="Helios",
            model_code="H-1",
            watt_peak="550",
            area_cm2="22700",
            efficiency_bp="2130",
            voc_mv="49800",
            isc_ma="13900",
            unit_price_cents="120.00",
            warranty_years="25",
        )


def test_transition_unknown_state(seeded_engine: Engine) -> None:
    with pytest.raises(InputError):
        seeded_engine.transition("customer", "acme", "bogus", "boss")
    with pytest.raises(RefusalError):
        seeded_engine.transition("customer", "acme", "on_hold", "boss")
