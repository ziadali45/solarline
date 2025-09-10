"""Legal matters workflow gates assert outcomes."""

from solarline import services_legal
from solarline.engine import Engine
from tests.conftest import (
    assert_gate,
    make_contract_dispute,
    make_legal_notice,
    make_limitation_deadline,
    make_settlement_agreement,
)


def test_settle_dispute_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_contract_dispute,
        services_legal.settle_dispute,
        "contract_dispute",
        "r8legal1bad",
        "r8legal1",
        "dispute_amount_invalid",
        "settled",
        path=("negotiating",),
        bad={"amount_cents": "0.00"},
        good={"grounds": "payment"},
    )


def test_sign_settlement_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_settlement_agreement,
        services_legal.sign_settlement,
        "settlement_agreement",
        "r8legal2bad",
        "r8legal2",
        "settlement_terms_invalid",
        "signed",
        path=(),
        bad={"settlement_cents": "99000.00"},
        good={"signed_on": "2027-08-15"},
    )


def test_protect_limitation_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_limitation_deadline,
        services_legal.protect_limitation,
        "limitation_deadline",
        "r8legal3bad",
        "r8legal3",
        "limitation_dates_unordered",
        "protected",
        path=(),
        bad={"expires_on": "2020-01-01"},
        good={"matter_ref": "MAT-01-2"},
    )


def test_serve_legal_notice_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_legal_notice,
        services_legal.serve_legal_notice,
        "legal_notice",
        "r8legal4bad",
        "r8legal4",
        "notice_terms_invalid",
        "served",
        path=(),
        bad={"cure_by_on": "2027-01-01"},
        good={"kind": "termination"},
    )
