"""Audit depth: mutations leave actor-stamped trail rows."""

from solarline.engine import Engine
from solarline.store import Store
from tests import conftest as makers


def test_create_and_transition_are_audited(seeded_engine: Engine, store: Store) -> None:
    makers.make_lightning_protection(seeded_engine)
    seeded_engine.transition("lightning_protection", "lp1", "installed", "boss")
    rows = store.query(
        "SELECT action, actor FROM audit_log WHERE entity = ? ORDER BY seq",
        ("lightning_protection",),
    )
    assert [row["action"] for row in rows] == ["create", "transition"]
    assert {row["actor"] for row in rows} == {"boss"}


def test_audit_rows_have_timestamps(seeded_engine: Engine, store: Store) -> None:
    makers.make_surge_device(seeded_engine)
    rows = store.query("SELECT at FROM audit_log WHERE entity = ?", ("surge_device",))
    assert rows
    assert all(row["at"] for row in rows)


def test_audit_detail_recorded(seeded_engine: Engine, store: Store) -> None:
    makers.make_arc_flash_study(seeded_engine)
    rows = store.query("SELECT detail FROM audit_log WHERE entity = ?", ("arc_flash_study",))
    assert rows
    assert all(isinstance(row["detail"], str) for row in rows)
