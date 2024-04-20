"""Reconciliation and diagnostics answer cleanly when empty."""

from solarline import checks, diagnostics
from solarline.engine import Engine
from solarline.store import Store


def test_all_checks_pass_empty(seeded_engine: Engine, store: Store) -> None:
    result = checks.run_checks(store, "2027-06-01")
    assert result["failures"] == 0
    rows = result["checks"]
    assert isinstance(rows, list)
    assert len(rows) == len(checks.CHECKS)
    assert all(row["status"] == "pass" for row in rows)


def test_diagnose_empty(seeded_engine: Engine, store: Store) -> None:
    bundle = diagnostics.diagnose(store, seeded_engine.catalog, "2027-06-01")
    integrity = bundle["integrity"]
    assert isinstance(integrity, dict)
    assert integrity["integrity_ok"] is True
    schema = bundle["schema"]
    assert isinstance(schema, dict)
    assert schema["up_to_date"] is True
