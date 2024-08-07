"""Round-five writes are audited and survive backup and restore."""

from pathlib import Path

from solarline import backup, services_charging
from solarline.engine import Engine
from solarline.store import Store
from tests import conftest as makers


def test_community_writes_are_audited(seeded_engine: Engine, store: Store) -> None:
    makers.seed_allocated_community(seeded_engine)
    rows = store.query(
        "SELECT entity, record_id, action, actor FROM audit_log "
        "WHERE entity IN ('energy_community', 'community_member', "
        "'allocation_period', 'member_bill') ORDER BY seq"
    )
    entities = {row["entity"] for row in rows}
    assert entities == {
        "energy_community",
        "community_member",
        "allocation_period",
        "member_bill",
    }
    assert all(row["actor"] == "boss" for row in rows)
    bill_rows = [row for row in rows if row["entity"] == "member_bill"]
    assert bill_rows[0]["record_id"] == "alloc1-member1"


def test_charging_writes_are_audited(seeded_engine: Engine, store: Store) -> None:
    makers.make_roaming_partner(seeded_engine)
    makers.make_charging_tariff(seeded_engine)
    services_charging.activate_charging_tariff(seeded_engine, "ctariff1", "boss")
    makers.make_charge_point(seeded_engine)
    services_charging.activate_charge_point(seeded_engine, "cp1", "boss")
    makers.make_charging_session(seeded_engine)
    services_charging.complete_session(seeded_engine, "sess1", "ctariff1", "boss")
    rows = store.query(
        "SELECT entity, action FROM audit_log WHERE entity IN "
        "('charge_point', 'charging_session', 'charging_tariff', "
        "'roaming_partner') ORDER BY seq"
    )
    assert {row["entity"] for row in rows} == {
        "charge_point",
        "charging_session",
        "charging_tariff",
        "roaming_partner",
    }
    session_actions = [row["action"] for row in rows if row["entity"] == "charging_session"]
    assert "transition" in session_actions or "update" in session_actions


def test_backup_restore_keeps_round5_records(
    seeded_engine: Engine, store: Store, tmp_path: Path
) -> None:
    makers.seed_allocated_community(seeded_engine)
    makers.make_charge_point(seeded_engine)
    target = tmp_path / "backup.db"
    result = backup.create_backup(store, str(target), "boss")
    assert Path(str(result["path"])).exists()
    backup.restore_backup(store, str(target), "boss")
    reopened = Store(store.path)
    try:
        bill = reopened.fetch("member_bill", "alloc1-member1")
        assert bill is not None and bill["amount_cents"] == 10080
        point = reopened.fetch("charge_point", "cp1")
        assert point is not None and point["code"] == "CP-01"
    finally:
        reopened.close()
