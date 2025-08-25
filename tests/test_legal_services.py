"""Legal matters workflow gates assert outcomes."""

import pytest

from solarline import errors, services_legal
from solarline.engine import Engine
from tests.conftest import (
    make_contract_dispute,
    make_legal_notice,
    make_limitation_deadline,
    make_settlement_agreement,
)


def test_settle_dispute_gate(seeded_engine: Engine) -> None:
    make_contract_dispute(seeded_engine, "r8legal1bad", amount_cents="0.00")
    seeded_engine.transition("contract_dispute", "r8legal1bad", "negotiating", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        services_legal.settle_dispute(seeded_engine, "r8legal1bad", "boss")
    assert caught.value.code == "dispute_amount_invalid"
    make_contract_dispute(seeded_engine, "r8legal1", grounds="payment")
    seeded_engine.transition("contract_dispute", "r8legal1", "negotiating", "boss")
    done = services_legal.settle_dispute(seeded_engine, "r8legal1", "boss")
    assert done["state"] == "settled"


def test_sign_settlement_gate(seeded_engine: Engine) -> None:
    make_settlement_agreement(seeded_engine, "r8legal2bad", settlement_cents="99000.00")
    with pytest.raises(errors.RefusalError) as caught:
        services_legal.sign_settlement(seeded_engine, "r8legal2bad", "boss")
    assert caught.value.code == "settlement_terms_invalid"
    make_settlement_agreement(seeded_engine, "r8legal2", signed_on="2027-08-15")
    done = services_legal.sign_settlement(seeded_engine, "r8legal2", "boss")
    assert done["state"] == "signed"


def test_protect_limitation_gate(seeded_engine: Engine) -> None:
    make_limitation_deadline(seeded_engine, "r8legal3bad", expires_on="2020-01-01")
    with pytest.raises(errors.RefusalError) as caught:
        services_legal.protect_limitation(seeded_engine, "r8legal3bad", "boss")
    assert caught.value.code == "limitation_dates_unordered"
    make_limitation_deadline(seeded_engine, "r8legal3", matter_ref="MAT-01-2")
    done = services_legal.protect_limitation(seeded_engine, "r8legal3", "boss")
    assert done["state"] == "protected"


def test_serve_legal_notice_gate(seeded_engine: Engine) -> None:
    make_legal_notice(seeded_engine, "r8legal4bad", cure_by_on="2027-01-01")
    with pytest.raises(errors.RefusalError) as caught:
        services_legal.serve_legal_notice(seeded_engine, "r8legal4bad", "boss")
    assert caught.value.code == "notice_terms_invalid"
    make_legal_notice(seeded_engine, "r8legal4", kind="termination")
    done = services_legal.serve_legal_notice(seeded_engine, "r8legal4", "boss")
    assert done["state"] == "served"
