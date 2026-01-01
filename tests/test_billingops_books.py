"""Billing operations book, checks and CLI assert outcomes."""

from solarline import reports, services_billingops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_direct_debit_mandate,
    make_late_payment_charge,
    make_refund_record,
    make_write_off,
)


def _seed_billingops(engine: Engine) -> None:
    make_direct_debit_mandate(engine, "r8billingops1")
    services_billingops.activate_direct_debit(engine, "r8billingops1", "boss")
    make_late_payment_charge(engine, "r8billingops2")
    services_billingops.apply_late_charge(engine, "r8billingops2", "boss")
    make_refund_record(engine, "r8billingops3")
    services_billingops.approve_refund(engine, "r8billingops3", "boss")
    make_write_off(engine, "r8billingops4")
    services_billingops.approve_write_off(engine, "r8billingops4", "boss")


def test_billingops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_billingops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "billingops", "2027-12-31")
    assert book["mandates_active"] == 1
    assert book["late_charge_cents"] == 1685
    assert book["refund_cents_paid"] == 0
    assert book["write_off_cents"] == 0


def test_billingops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_billingops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "active_mandate_typical_over_max",
            "applied_late_charge_invalid",
            "approved_refund_over_paid",
            "approved_write_off_too_young",
        ),
    )
    store.execute(
        "UPDATE direct_debit_mandate SET typical_cents = 900000 WHERE id = 'r8billingops1'"
    )
    assert "active_mandate_typical_over_max" in failing_checks(store)


def test_billingops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(
        seeded_engine, make_direct_debit_mandate, "r8billingops1", "direct_debit_mandate"
    )
    assert_duplicate(
        seeded_engine, make_late_payment_charge, "r8billingops2", "late_payment_charge"
    )
    assert_duplicate(seeded_engine, make_refund_record, "r8billingops3", "refund_record")
    assert_duplicate(seeded_engine, make_write_off, "r8billingops4", "write_off")


def test_billingops_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "billingops",
        ("direct_debit_mandate", "late_payment_charge", "refund_record", "write_off"),
        ("mandates_active", "late_charge_cents", "refund_cents_paid", "write_off_cents"),
    )
