"""Treasury book, checks and CLI assert outcomes."""

from solarline import reports, services_treasury
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_book_cli,
    assert_checks_clean,
    assert_duplicate,
    failing_checks,
    make_bank_mandate,
    make_credit_facility,
    make_fx_hedge,
    make_payment_run,
)


def _seed_treasury(engine: Engine) -> None:
    make_bank_mandate(engine, "r8treasury1")
    services_treasury.activate_bank_mandate(engine, "r8treasury1", "boss")
    make_payment_run(engine, "r8treasury2")
    services_treasury.approve_payment_run(engine, "r8treasury2", "boss")
    make_fx_hedge(engine, "r8treasury3")
    services_treasury.settle_fx_hedge(engine, "r8treasury3", "boss")
    make_credit_facility(engine, "r8treasury4")
    services_treasury.activate_credit_facility(engine, "r8treasury4", "boss")


def test_treasury_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_treasury(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "treasury", "2027-12-31")
    assert book["mandates_active"] == 1
    assert book["payment_run_cents"] == 0
    assert book["hedge_notional_cents"] == 0
    assert book["facility_headroom_cents"] == 135000000


def test_treasury_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_treasury(seeded_engine)
    assert_checks_clean(
        store,
        (
            "active_mandate_signatures_invalid",
            "approved_payment_run_over_limit",
            "settled_hedge_terms_invalid",
            "active_facility_overdrawn",
        ),
    )
    store.execute("UPDATE bank_mandate SET required_signatures = 9 WHERE id = 'r8treasury1'")
    assert "active_mandate_signatures_invalid" in failing_checks(store)


def test_treasury_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(seeded_engine, make_bank_mandate, "r8treasury1", "bank_mandate")
    assert_duplicate(seeded_engine, make_payment_run, "r8treasury2", "payment_run")
    assert_duplicate(seeded_engine, make_fx_hedge, "r8treasury3", "fx_hedge")
    assert_duplicate(seeded_engine, make_credit_facility, "r8treasury4", "credit_facility")


def test_treasury_cli_report(run_cli: RunCli) -> None:
    assert_book_cli(
        run_cli,
        "treasury",
        ("bank_mandate", "payment_run", "fx_hedge", "credit_facility"),
        ("mandates_active", "payment_run_cents", "hedge_notional_cents", "facility_headroom_cents"),
    )
