"""Each reconciliation check catches its planted drift by name."""

from solarline import checks
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    make_assignment,
    make_contract_renewal,
    make_crew,
    make_goods_receipt,
    make_incident_report,
    make_milestone,
    make_performance_guarantee,
    make_ppe_item,
    make_project,
    make_quote,
    make_sla_credit,
    make_spare_part,
    make_stock_movement,
    make_telemetry_import,
    make_training_record,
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
    make_telemetry_import(
        seeded_engine, "ti1", source="meter_csv", rows_received="10", rows_accepted="10"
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
    store.execute("UPDATE service_contract SET ends_on = '2027-01-01' WHERE id = 'sc1'")
    assert "contract_expired_still_active" in failing_names(store)


def test_training_expired_drift(seeded_engine: Engine, store: Store) -> None:
    make_training_record(seeded_engine, "tr1", completed_on="2024-01-10", expires_on="2027-01-10")
    seeded_engine.transition("training_record", "tr1", "verified", "boss")
    assert "training_expired_still_verified" in failing_names(store)


def test_ppe_overdue_drift(seeded_engine: Engine, store: Store) -> None:
    make_ppe_item(seeded_engine, "ppe1")
    assert "ppe_inspection_overdue" in failing_names(store)


def test_purchase_lines_drift(seeded_engine: Engine, store: Store) -> None:
    from tests.test_procurement import make_order

    make_order(seeded_engine)
    seeded_engine.transition("purchase_order", "po1", "sent", "boss")
    assert "purchase_lines_vs_subtotal" in failing_names(store)


def test_sla_credit_without_shortfall_drift(seeded_engine: Engine, store: Store) -> None:
    from tests.test_contracts import make_contract

    make_contract(seeded_engine)
    make_sla_credit(seeded_engine, "sla1", measured_availability_bp="9950", reason="No shortfall")
    assert "sla_credit_without_shortfall" in failing_names(store)


def test_goods_receipts_exceed_ordered_drift(seeded_engine: Engine, store: Store) -> None:
    from tests.test_procurement import make_order

    make_order(seeded_engine)
    make_goods_receipt(seeded_engine, "grx", units_received="99")
    seeded_engine.transition("goods_receipt", "grx", "verified", "boss")
    assert "goods_receipts_exceed_ordered" in failing_names(store)


def test_crew_double_booked_drift(seeded_engine: Engine, store: Store) -> None:
    make_project(seeded_engine)
    make_crew(seeded_engine, "crew-a")
    make_assignment(seeded_engine, "as1")
    make_assignment(seeded_engine, "as2", starts_on="2027-02-06", ends_on="2027-02-07")
    # Plant drift directly: the create invariant refuses overlaps, so
    # only an out-of-band edit can produce this state.
    store.execute("UPDATE assignment SET starts_on = '2027-02-03' WHERE id = 'as2'")
    assert "crew_double_booked" in failing_names(store)


def test_incident_open_stale_drift(seeded_engine: Engine, store: Store) -> None:
    make_incident_report(seeded_engine, "ir1", occurred_on="2027-01-01")
    assert "incident_open_stale" in failing_names(store)


def test_renewal_on_expired_contract_drift(seeded_engine: Engine, store: Store) -> None:
    from tests.test_contracts import make_contract

    make_contract(seeded_engine)
    seeded_engine.transition("service_contract", "sc1", "active", "boss")
    make_contract_renewal(seeded_engine, "cr1")
    seeded_engine.transition("service_contract", "sc1", "expired", "boss")
    assert "renewal_on_expired_contract" in failing_names(store)


def test_guarantee_elapsed_unmeasured_drift(seeded_engine: Engine, store: Store) -> None:
    from tests.test_contracts import make_contract

    make_contract(seeded_engine)
    make_performance_guarantee(
        seeded_engine, "pg1", shortfall_rate_bp="500", assessed_on="2027-03-01"
    )
    assert "guarantee_period_elapsed_unmeasured" in failing_names(store)


def test_ppe_without_verified_training_drift(seeded_engine: Engine, store: Store) -> None:
    make_ppe_item(seeded_engine, "ppe1", issued_on="2027-02-01", inspection_due_on="2027-08-01")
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


def test_field_checks_builds_comparison_sql() -> None:
    from solarline.checkspec import field_checks

    (check,) = field_checks(
        "closed_spares_short|Closed spares audits counted every line|"
        "spares_audit|lines_expected|lines_counted|closed|<"
    )
    assert check.name == "closed_spares_short"
    assert "FROM spares_audit WHERE state = 'closed'" in check.sql
    assert "lines_counted < lines_expected" in check.sql


def test_field_checks_refuses_unknown_operator() -> None:
    import pytest

    from solarline.checkspec import field_checks

    with pytest.raises(ValueError, match="unknown check operator"):
        field_checks("x|X|spares_audit|a|b|closed|~")


def test_field_gate_unknown_operator() -> None:
    import pytest

    from solarline import workflow

    with pytest.raises(ValueError, match="unknown field gate operator"):
        workflow.field_gate("ops.manage thing open done a ~~ b code|message")
