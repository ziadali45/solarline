"""Audit trail and pagination cover round-four records."""

from solarline import audit, services_crm
from solarline.engine import Engine
from solarline.store import Store
from tests import conftest as makers


def test_lead_lifecycle_audited(seeded_engine: Engine, store: Store) -> None:
    makers.make_lead(seeded_engine)
    services_crm.qualify_lead(seeded_engine, "lead1", 5000, "boss")
    rows = audit.history(store, "lead", "lead1", 10)
    actions = [row["action"] for row in rows]
    assert "create" in actions
    assert all(row["actor"] == "boss" for row in rows)


def test_lead_pagination_exhaustive(seeded_engine: Engine) -> None:
    for index in range(25):
        makers.make_lead(
            seeded_engine,
            f"lead{index:02d}",
            email=f"lead{index}@example.com",
        )
    seen: list[str] = []
    offset = 0
    while True:
        page = seeded_engine.list("lead", "boss", limit=10, offset=offset)
        if not page:
            break
        seen.extend(str(row["id"]) for row in page)
        offset += len(page)
    assert len(seen) == 25
    assert len(set(seen)) == 25


def test_lead_list_state_filter(seeded_engine: Engine) -> None:
    makers.make_lead(seeded_engine)
    makers.make_lead(seeded_engine, "lead2", email="two@example.com")
    services_crm.qualify_lead(seeded_engine, "lead1", 5000, "boss")
    qualified = seeded_engine.list("lead", "boss", state="qualified")
    assert [row["id"] for row in qualified] == ["lead1"]
    fresh = seeded_engine.list("lead", "boss", state="new")
    assert [row["id"] for row in fresh] == ["lead2"]
