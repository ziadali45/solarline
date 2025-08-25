"""Legal matters book, checks and CLI assert outcomes."""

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
    make_contract_dispute,
    make_legal_notice,
    make_limitation_deadline,
    make_settlement_agreement,
)


def _seed_legal(engine: Engine) -> None:
    make_contract_dispute(engine, "r8legal1")
    engine.transition("contract_dispute", "r8legal1", "negotiating", "boss")
    from solarline import services_legal

    services_legal.settle_dispute(engine, "r8legal1", "boss")
    make_settlement_agreement(engine, "r8legal2")
    from solarline import services_legal

    services_legal.sign_settlement(engine, "r8legal2", "boss")
    make_limitation_deadline(engine, "r8legal3")
    from solarline import services_legal

    services_legal.protect_limitation(engine, "r8legal3", "boss")
    make_legal_notice(engine, "r8legal4")
    from solarline import services_legal

    services_legal.serve_legal_notice(engine, "r8legal4", "boss")


def test_legal_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_legal(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "legal", "2027-12-31")
    assert book["disputes_open_cents"] == 0
    assert book["settlement_cents_signed"] == 3000000
    assert book["limitations_tracked"] == 0
    assert book["notices_served"] == 1


def test_legal_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_legal(seeded_engine)
    result = checks.run_checks(store, "2027-12-31")
    failing = {c["check"] for c in result["checks"] if c["status"] == "fail"}
    assert "settled_dispute_no_amount" not in failing
    assert "signed_settlement_over_claim" not in failing
    assert "protected_limitation_unordered" not in failing
    assert "served_notice_terms_invalid" not in failing
    store.execute("UPDATE contract_dispute SET amount_cents = 0 WHERE id = 'r8legal1'")
    result = checks.run_checks(store, "2027-12-31")
    failing = {c["check"] for c in result["checks"] if c["status"] == "fail"}
    assert "settled_dispute_no_amount" in failing


def test_legal_duplicate_refused(seeded_engine: Engine) -> None:
    make_contract_dispute(seeded_engine, "r8legal1")
    with pytest.raises(errors.RefusalError) as caught:
        make_contract_dispute(seeded_engine, "r8legal1dup")
    assert caught.value.code == "duplicate_contract_dispute"
    make_settlement_agreement(seeded_engine, "r8legal2")
    with pytest.raises(errors.RefusalError) as caught:
        make_settlement_agreement(seeded_engine, "r8legal2dup")
    assert caught.value.code == "duplicate_settlement_agreement"
    make_limitation_deadline(seeded_engine, "r8legal3")
    with pytest.raises(errors.RefusalError) as caught:
        make_limitation_deadline(seeded_engine, "r8legal3dup")
    assert caught.value.code == "duplicate_limitation_deadline"
    make_legal_notice(seeded_engine, "r8legal4")
    with pytest.raises(errors.RefusalError) as caught:
        make_legal_notice(seeded_engine, "r8legal4dup")
    assert caught.value.code == "duplicate_legal_notice"


def test_legal_cli_report(run_cli: RunCli) -> None:
    bootstrap_cli(run_cli)
    cli_site(run_cli)
    cli_seed_record(run_cli, "contract_dispute", "r8legal1")
    cli_seed_record(run_cli, "settlement_agreement", "r8legal2")
    cli_seed_record(run_cli, "limitation_deadline", "r8legal3")
    cli_seed_record(run_cli, "legal_notice", "r8legal4")
    code, out, err = run_cli("--json", "report", "legal", "--as-of", "2027-12-31")
    assert code == 0, err
    book = json.loads(out)
    assert "disputes_open_cents" in book
    assert "settlement_cents_signed" in book
    assert "limitations_tracked" in book
    assert "notices_served" in book
