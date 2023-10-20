"""Each reconciliation check catches its planted drift by name."""

from solarline import checks
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    create,
    make_milestone,
    make_project,
    make_quote,
    make_spare_part,
    make_stock_movement,
    make_warranty,
)


def failing_names(store: Store) -> set[str]:
    result = checks.run_checks(store, "2027-06-01")
    return {c["check"] for c in result["checks"] if c["status"] == "fail"}


def test_quote_lines_drift(seeded_engine: Engine, store: Store) -> None:
    make_quote(seeded_engine)
    seeded_engine.transition("quote", "q1", "sent", "boss")
    assert "quote_lines_vs_subtotal" in failing_names(store)


def test_warranty_expired_drift(seeded_engine: Engine, store: Store) -> None:
    make_warranty(seeded_engine, "w1")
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
    make_milestone(
        seeded_engine,
        "ms1",
        label="A",
        share_bp="6000",
        amount_cents="100.00",
        due_on="2027-03-01",
        trigger="handover",
    )
    store.execute("UPDATE milestone SET share_bp = 11000 WHERE id = 'ms1'")
    assert "milestone_shares_whole" in failing_names(store)


def test_stock_negative_drift(seeded_engine: Engine, store: Store) -> None:
    make_spare_part(seeded_engine, "mc4")
    make_stock_movement(seeded_engine, "sm1", quantity_delta="10", moved_on="2027-02-01")
    store.execute("UPDATE stock_movement SET quantity_delta = -3 WHERE id = 'sm1'")
    assert "stock_balance_non_negative" in failing_names(store)


def test_clean_books_pass(seeded_engine: Engine, store: Store) -> None:
    result = checks.run_checks(store, "2027-06-01")
    assert result["failures"] == 0
    assert all(c["status"] == "pass" for c in result["checks"])
    assert len(result["checks"]) == len(checks.CHECKS)


def test_contract_expired_drift(seeded_engine: Engine, store: Store) -> None:
    from tests.test_contracts import make_contract

    make_contract(seeded_engine)
    seeded_engine.transition("service_contract", "sc1", "active", "boss")
    seeded_engine.update("service_contract", "sc1", {"ends_on": "2027-01-01"}, "boss")
    assert "contract_expired_still_active" in failing_names(store)


def test_training_expired_drift(seeded_engine: Engine, store: Store) -> None:
    create(
        seeded_engine,
        "training_record",
        "tr1",
        staff_id="boss",
        course="first_aid",
        completed_on="2024-01-10",
        expires_on="2027-01-10",
        provider="MedSafe",
        passed="true",
    )
    seeded_engine.transition("training_record", "tr1", "verified", "boss")
    assert "training_expired_still_verified" in failing_names(store)


def test_ppe_overdue_drift(seeded_engine: Engine, store: Store) -> None:
    create(
        seeded_engine,
        "ppe_item",
        "ppe1",
        staff_id="boss",
        kind="harness",
        issued_on="2026-07-15",
        inspection_due_on="2027-01-15",
        fit_checked="true",
    )
    assert "ppe_inspection_overdue" in failing_names(store)


def test_purchase_lines_drift(seeded_engine: Engine, store: Store) -> None:
    from tests.test_procurement import make_order

    make_order(seeded_engine)
    seeded_engine.transition("purchase_order", "po1", "sent", "boss")
    assert "purchase_lines_vs_subtotal" in failing_names(store)


def test_sla_credit_without_shortfall_drift(seeded_engine: Engine, store: Store) -> None:
    from tests.test_contracts import make_contract

    make_contract(seeded_engine)
    create(
        seeded_engine,
        "sla_credit",
        "sla1",
        contract_id="sc1",
        period_start="2027-03-01",
        period_end="2027-03-31",
        measured_availability_bp="9950",
        target_availability_bp="9900",
        credit_cents="60.00",
        reason="No shortfall",
    )
    assert "sla_credit_without_shortfall" in failing_names(store)


def test_goods_receipts_exceed_ordered_drift(seeded_engine: Engine, store: Store) -> None:
    from tests.test_procurement import make_order

    make_order(seeded_engine)
    create(
        seeded_engine,
        "goods_receipt",
        "grx",
        order_id="po1",
        received_on="2027-02-20",
        received_by_id="boss",
        units_received="99",
        units_rejected="0",
    )
    seeded_engine.transition("goods_receipt", "grx", "verified", "boss")
    assert "goods_receipts_exceed_ordered" in failing_names(store)


def test_crew_double_booked_drift(seeded_engine: Engine, store: Store) -> None:
    make_project(seeded_engine)
    create(
        seeded_engine,
        "crew",
        "crew-a",
        name="Alpha",
        lead_id="boss",
        size="4",
        specialism="roof",
    )
    create(
        seeded_engine,
        "assignment",
        "as1",
        project_id="pr1",
        crew_id="crew-a",
        starts_on="2027-02-01",
        ends_on="2027-02-05",
        role="install",
    )
    create(
        seeded_engine,
        "assignment",
        "as2",
        project_id="pr1",
        crew_id="crew-a",
        starts_on="2027-02-06",
        ends_on="2027-02-07",
        role="install",
    )
    # Plant drift directly: the create invariant refuses overlaps, so
    # only an out-of-band edit can produce this state.
    store.execute("UPDATE assignment SET starts_on = '2027-02-03' WHERE id = 'as2'")
    assert "crew_double_booked" in failing_names(store)


def test_incident_open_stale_drift(seeded_engine: Engine, store: Store) -> None:
    create(
        seeded_engine,
        "incident_report",
        "ir1",
        reported_by_id="boss",
        occurred_on="2027-01-01",
        kind="near_miss",
        severity="minor",
        summary="Dropped tool",
        lost_days="0",
    )
    assert "incident_open_stale" in failing_names(store)


def test_renewal_on_expired_contract_drift(seeded_engine: Engine, store: Store) -> None:
    from tests.test_contracts import make_contract

    make_contract(seeded_engine)
    seeded_engine.transition("service_contract", "sc1", "active", "boss")
    create(
        seeded_engine,
        "contract_renewal",
        "cr1",
        contract_id="sc1",
        offered_on="2027-06-01",
        new_ends_on="2029-02-28",
        new_annual_fee_cents="2520.00",
        uplift_bp="500",
    )
    seeded_engine.transition("service_contract", "sc1", "expired", "boss")
    assert "renewal_on_expired_contract" in failing_names(store)


def test_guarantee_elapsed_unmeasured_drift(seeded_engine: Engine, store: Store) -> None:
    from tests.test_contracts import make_contract

    make_contract(seeded_engine)
    create(
        seeded_engine,
        "performance_guarantee",
        "pg1",
        contract_id="sc1",
        guaranteed_yield_wh="11000000",
        measurement_years="1",
        shortfall_rate_bp="500",
        cap_cents="1000.00",
        assessed_on="2027-03-01",
    )
    assert "guarantee_period_elapsed_unmeasured" in failing_names(store)


def test_ppe_without_verified_training_drift(seeded_engine: Engine, store: Store) -> None:
    create(
        seeded_engine,
        "ppe_item",
        "ppe1",
        staff_id="boss",
        kind="harness",
        issued_on="2027-02-01",
        inspection_due_on="2027-08-01",
        fit_checked="true",
    )
    assert "ppe_issued_to_expired_training" in failing_names(store)


def test_escalated_alert_without_fault_drift(seeded_engine: Engine, store: Store) -> None:
    from tests.conftest import make_monitoring_alert

    make_monitoring_alert(seeded_engine, "al1")
    seeded_engine.transition("monitoring_alert", "al1", "escalated", "boss")
    assert "open_alert_without_fault" in failing_names(store)


def test_project_without_manager_training_drift(seeded_engine: Engine, store: Store) -> None:
    make_project(seeded_engine)
    seeded_engine.transition("project", "pr1", "scheduled", "boss")
    seeded_engine.transition("project", "pr1", "installing", "boss")
    assert "project_without_manager_training" in failing_names(store)
