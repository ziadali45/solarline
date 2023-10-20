"""Diagnostics: integrity, schema status, backlog and counts."""

from solarline import diagnostics
from solarline.catalog import build_catalog
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import create


def test_diagnose_bundle(seeded_engine: Engine, store: Store) -> None:
    result = diagnostics.diagnose(store, build_catalog(), "2027-02-01")
    assert result["integrity"]["integrity_ok"] is True
    assert result["integrity"]["foreign_key_violations"] == 0
    assert result["schema"]["up_to_date"] is True
    assert result["records"]["counts"]["customer"] == 1
    assert result["records"]["total"] >= 3


def test_backlog_counts_open_work(seeded_engine: Engine, store: Store) -> None:
    create(seeded_engine, "task", "t1", title="Call", due_on="2027-02-01", priority="low")
    create(
        seeded_engine,
        "fault_ticket",
        "f1",
        site_id="site1",
        category="inverter",
        severity="major",
        reported_on="2027-01-20",
        due_on="2027-01-25",
        summary="Fan alarm",
        lost_yield_wh="0",
    )
    backlog = diagnostics.backlog(store, "2027-02-01")
    assert backlog["open_tasks"] == 1
    assert backlog["open_faults"] == 1
    assert backlog["overdue_faults"] == 1
    assert backlog["sent_quotes"] == 0


def test_backlog_includes_contracts_and_safety(seeded_engine: Engine, store: Store) -> None:
    from tests.conftest import create
    from tests.test_contracts import make_contract

    make_contract(seeded_engine)
    seeded_engine.transition("service_contract", "sc1", "active", "boss")
    create(
        seeded_engine,
        "incident_report",
        "ir1",
        reported_by_id="boss",
        occurred_on="2027-02-03",
        kind="near_miss",
        severity="minor",
        summary="Dropped tool",
        lost_days="0",
    )
    result = diagnostics.backlog(store, "2028-03-01")
    assert result["active_contracts"] == 1
    assert result["expiring_contracts"] == 1
    assert result["open_incidents"] == 1


def test_audit_and_storage_summary(seeded_engine: Engine, store: Store) -> None:
    audit = diagnostics.audit_summary(store)
    assert audit["entries"] >= 3
    assert audit["latest_seq"] >= 3
    storage = diagnostics.storage_summary(store)
    assert storage["page_size_bytes"] > 0
    assert storage["database_bytes"] == storage["page_size_bytes"] * storage["page_count"]
    bundle = diagnostics.diagnose(store, build_catalog(), "2027-02-01")
    assert bundle["audit"]["entries"] == audit["entries"]
    assert bundle["storage"]["database_bytes"] > 0
