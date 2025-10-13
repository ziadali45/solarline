"""Treasury workflow gates assert outcomes."""

from solarline import services_treasury
from solarline.engine import Engine
from tests.conftest import (
    assert_refusal,
    make_bank_mandate,
    make_credit_facility,
    make_fx_hedge,
    make_payment_run,
)


def test_activate_bank_mandate_gate(seeded_engine: Engine) -> None:
    make_bank_mandate(seeded_engine, "r8treasury1bad", required_signatures="9")
    with assert_refusal("mandate_signatures_invalid"):
        services_treasury.activate_bank_mandate(seeded_engine, "r8treasury1bad", "boss")
    make_bank_mandate(seeded_engine, "r8treasury1", account_ref="ACC-01-2")
    done = services_treasury.activate_bank_mandate(seeded_engine, "r8treasury1", "boss")
    assert done["state"] == "active"


def test_approve_payment_run_gate(seeded_engine: Engine) -> None:
    make_payment_run(seeded_engine, "r8treasury2bad", total_cents="999000.00")
    with assert_refusal("payment_run_over_limit"):
        services_treasury.approve_payment_run(seeded_engine, "r8treasury2bad", "boss")
    make_payment_run(seeded_engine, "r8treasury2", approved_by="boss-2")
    done = services_treasury.approve_payment_run(seeded_engine, "r8treasury2", "boss")
    assert done["state"] == "approved"


def test_settle_fx_hedge_gate(seeded_engine: Engine) -> None:
    make_fx_hedge(seeded_engine, "r8treasury3bad", notional_cents="0")
    with assert_refusal("hedge_terms_invalid"):
        services_treasury.settle_fx_hedge(seeded_engine, "r8treasury3bad", "boss")
    make_fx_hedge(seeded_engine, "r8treasury3", currency_pair="EURUSD-2")
    done = services_treasury.settle_fx_hedge(seeded_engine, "r8treasury3", "boss")
    assert done["state"] == "settled"


def test_activate_credit_facility_gate(seeded_engine: Engine) -> None:
    make_credit_facility(seeded_engine, "r8treasury4bad", drawn_cents="9990000.00")
    with assert_refusal("facility_overdrawn"):
        services_treasury.activate_credit_facility(seeded_engine, "r8treasury4bad", "boss")
    make_credit_facility(seeded_engine, "r8treasury4", lender="NorthBank-2")
    done = services_treasury.activate_credit_facility(seeded_engine, "r8treasury4", "boss")
    assert done["state"] == "active"
