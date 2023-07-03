"""Each reconciliation check catches its planted drift by name."""

from solarline import checks
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import create, make_project, make_quote


def failing_names(store: Store) -> set[str]:
    result = checks.run_checks(store, "2027-06-01")
    return {c["check"] for c in result["checks"] if c["status"] == "fail"}


def test_quote_lines_drift(seeded_engine: Engine, store: Store) -> None:
    make_quote(seeded_engine)
    seeded_engine.transition("quote", "q1", "sent", "boss")
    assert "quote_lines_vs_subtotal" in failing_names(store)


def test_warranty_expired_drift(seeded_engine: Engine, store: Store) -> None:
    create(
        seeded_engine,
        "warranty",
        "w1",
        site_id="site1",
        component="panel",
        manufacturer="Helios",
        starts_on="2020-01-01",
        expires_on="2025-01-01",
        cover_limit_cents="100.00",
    )
    assert "warranty_expired_still_active" in failing_names(store)


def test_telemetry_drift_via_sql(seeded_engine: Engine, store: Store) -> None:
    create(
        seeded_engine,
        "telemetry_import",
        "ti1",
        site_id="site1",
        source="meter_csv",
        period_start="2027-03-01",
        period_end="2027-03-31",
        rows_received="10",
        rows_accepted="10",
    )
    store.execute("UPDATE telemetry_import SET rows_accepted = 11 WHERE id = 'ti1'")
    assert "telemetry_rows_accepted_within_received" in failing_names(store)


def test_milestone_shares_drift(seeded_engine: Engine, store: Store) -> None:
    make_project(seeded_engine)
    create(
        seeded_engine,
        "milestone",
        "ms1",
        project_id="pr1",
        label="A",
        share_bp="6000",
        amount_cents="100.00",
        due_on="2027-03-01",
        trigger="handover",
    )
    store.execute("UPDATE milestone SET share_bp = 11000 WHERE id = 'ms1'")
    assert "milestone_shares_whole" in failing_names(store)


def test_stock_negative_drift(seeded_engine: Engine, store: Store) -> None:
    create(
        seeded_engine,
        "spare_part",
        "mc4",
        sku="MC4-SET",
        description="MC4 pair",
        category="connector",
        reorder_level="5",
        unit_cost_cents="3.50",
    )
    create(
        seeded_engine,
        "stock_movement",
        "sm1",
        part_id="mc4",
        kind="receipt",
        quantity_delta="10",
        moved_on="2027-02-01",
    )
    store.execute("UPDATE stock_movement SET quantity_delta = -3 WHERE id = 'sm1'")
    assert "stock_balance_non_negative" in failing_names(store)


def test_clean_books_pass(seeded_engine: Engine, store: Store) -> None:
    result = checks.run_checks(store, "2027-06-01")
    assert result["failures"] == 0
    assert all(c["status"] == "pass" for c in result["checks"])
    assert len(result["checks"]) == len(checks.CHECKS)
