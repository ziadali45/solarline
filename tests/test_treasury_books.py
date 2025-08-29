"""Treasury book, checks and CLI assert outcomes."""

import json

import pytest

from solarline import checks, errors, reports
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    bootstrap_cli,
    cli_seed_record,
    cli_site,
    make_bank_mandate,
    make_credit_facility,
    make_fx_hedge,
    make_payment_run,
)


def _seed_treasury(engine: Engine) -> None:
    make_bank_mandate(engine, "r8treasury1")
    from solarline import services_treasury

    services_treasury.activate_bank_mandate(engine, "r8treasury1", "boss")
    make_payment_run(engine, "r8treasury2")
    from solarline import services_treasury

    services_treasury.approve_payment_run(engine, "r8treasury2", "boss")
    make_fx_hedge(engine, "r8treasury3")
    from solarline import services_treasury

    services_treasury.settle_fx_hedge(engine, "r8treasury3", "boss")
    make_credit_facility(engine, "r8treasury4")
    from solarline import services_treasury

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
    result = checks.run_checks(store, "2027-12-31")
    failing = {c["check"] for c in result["checks"] if c["status"] == "fail"}
    assert "active_mandate_signatures_invalid" not in failing
    assert "approved_payment_run_over_limit" not in failing
    assert "settled_hedge_terms_invalid" not in failing
    assert "active_facility_overdrawn" not in failing
    store.execute("UPDATE bank_mandate SET required_signatures = 9 WHERE id = 'r8treasury1'")
    result = checks.run_checks(store, "2027-12-31")
    failing = {c["check"] for c in result["checks"] if c["status"] == "fail"}
    assert "active_mandate_signatures_invalid" in failing


def test_treasury_duplicate_refused(seeded_engine: Engine) -> None:
    make_bank_mandate(seeded_engine, "r8treasury1")
    with pytest.raises(errors.RefusalError) as caught:
        make_bank_mandate(seeded_engine, "r8treasury1dup")
    assert caught.value.code == "duplicate_bank_mandate"
    make_payment_run(seeded_engine, "r8treasury2")
    with pytest.raises(errors.RefusalError) as caught:
        make_payment_run(seeded_engine, "r8treasury2dup")
    assert caught.value.code == "duplicate_payment_run"
    make_fx_hedge(seeded_engine, "r8treasury3")
    with pytest.raises(errors.RefusalError) as caught:
        make_fx_hedge(seeded_engine, "r8treasury3dup")
    assert caught.value.code == "duplicate_fx_hedge"
    make_credit_facility(seeded_engine, "r8treasury4")
    with pytest.raises(errors.RefusalError) as caught:
        make_credit_facility(seeded_engine, "r8treasury4dup")
    assert caught.value.code == "duplicate_credit_facility"


def test_treasury_cli_report(run_cli: RunCli) -> None:
    bootstrap_cli(run_cli)
    cli_site(run_cli)
    cli_seed_record(run_cli, "bank_mandate", "r8treasury1")
    cli_seed_record(run_cli, "payment_run", "r8treasury2")
    cli_seed_record(run_cli, "fx_hedge", "r8treasury3")
    cli_seed_record(run_cli, "credit_facility", "r8treasury4")
    code, out, err = run_cli("--json", "report", "treasury", "--as-of", "2027-12-31")
    assert code == 0, err
    book = json.loads(out)
    assert "mandates_active" in book
    assert "payment_run_cents" in book
    assert "hedge_notional_cents" in book
    assert "facility_headroom_cents" in book
