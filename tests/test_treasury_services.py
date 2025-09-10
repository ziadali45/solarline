"""Treasury workflow gates assert outcomes."""

from solarline import services_treasury
from solarline.engine import Engine
from tests.conftest import (
    assert_gate,
    make_bank_mandate,
    make_credit_facility,
    make_fx_hedge,
    make_payment_run,
)


def test_activate_bank_mandate_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_bank_mandate,
        services_treasury.activate_bank_mandate,
        "bank_mandate",
        "r8treasury1bad",
        "r8treasury1",
        "mandate_signatures_invalid",
        "active",
        path=(),
        bad={"required_signatures": "9"},
        good={"account_ref": "ACC-01-2"},
    )


def test_approve_payment_run_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_payment_run,
        services_treasury.approve_payment_run,
        "payment_run",
        "r8treasury2bad",
        "r8treasury2",
        "payment_run_over_limit",
        "approved",
        path=(),
        bad={"total_cents": "999000.00"},
        good={"approved_by": "boss-2"},
    )


def test_settle_fx_hedge_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_fx_hedge,
        services_treasury.settle_fx_hedge,
        "fx_hedge",
        "r8treasury3bad",
        "r8treasury3",
        "hedge_terms_invalid",
        "settled",
        path=(),
        bad={"notional_cents": "0"},
        good={"currency_pair": "EURUSD-2"},
    )


def test_activate_credit_facility_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_credit_facility,
        services_treasury.activate_credit_facility,
        "credit_facility",
        "r8treasury4bad",
        "r8treasury4",
        "facility_overdrawn",
        "active",
        path=(),
        bad={"drawn_cents": "9990000.00"},
        good={"lender": "NorthBank-2"},
    )
