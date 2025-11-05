"""Billing operations workflow gates assert outcomes."""

from solarline import services_billingops
from solarline.engine import Engine
from tests.conftest import (
    assert_refusal,
    make_direct_debit_mandate,
    make_late_payment_charge,
    make_refund_record,
    make_write_off,
)


def test_activate_direct_debit_gate(seeded_engine: Engine) -> None:
    make_direct_debit_mandate(seeded_engine, "r8billingops1bad", typical_cents="9000.00")
    with assert_refusal("mandate_typical_over_max"):
        services_billingops.activate_direct_debit(seeded_engine, "r8billingops1bad", "boss")
    make_direct_debit_mandate(seeded_engine, "r8billingops1", mandate_ref="DD-001-2")
    done = services_billingops.activate_direct_debit(seeded_engine, "r8billingops1", "boss")
    assert done["state"] == "active"


def test_apply_late_charge_gate(seeded_engine: Engine) -> None:
    make_late_payment_charge(seeded_engine, "r8billingops2bad", days_late="0")
    with assert_refusal("late_charge_invalid"):
        services_billingops.apply_late_charge(seeded_engine, "r8billingops2bad", "boss")
    make_late_payment_charge(seeded_engine, "r8billingops2", overdue_cents="2401.00")
    done = services_billingops.apply_late_charge(seeded_engine, "r8billingops2", "boss")
    assert done["state"] == "applied"


def test_approve_refund_gate(seeded_engine: Engine) -> None:
    make_refund_record(seeded_engine, "r8billingops3bad", amount_cents="9999.00")
    with assert_refusal("refund_over_paid"):
        services_billingops.approve_refund(seeded_engine, "r8billingops3bad", "boss")
    make_refund_record(seeded_engine, "r8billingops3", reason="overpayment-2")
    done = services_billingops.approve_refund(seeded_engine, "r8billingops3", "boss")
    assert done["state"] == "approved"


def test_approve_write_off_gate(seeded_engine: Engine) -> None:
    make_write_off(seeded_engine, "r8billingops4bad", age_days="90")
    with assert_refusal("write_off_too_young"):
        services_billingops.approve_write_off(seeded_engine, "r8billingops4bad", "boss")
    make_write_off(seeded_engine, "r8billingops4", amount_cents="781.00")
    done = services_billingops.approve_write_off(seeded_engine, "r8billingops4", "boss")
    assert done["state"] == "approved"
