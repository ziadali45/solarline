"""Insurance workflows: cover, endorsements and claim payments."""

import pytest

from solarline import errors, services_insurance
from solarline.engine import Engine
from tests.conftest import (
    make_claim_notice,
    make_claim_payment,
    make_insurance_policy,
    make_policy_endorsement,
)


def _live_policy(engine: Engine) -> None:
    make_insurance_policy(engine)
    services_insurance.activate_policy(engine, "pol1", "boss")


def _open_claim(engine: Engine) -> None:
    _live_policy(engine)
    make_claim_notice(engine)
    services_insurance.acknowledge_claim(engine, "claim1", "2027-03-17", "boss")
    engine.transition("claim_notice", "claim1", "investigating", "boss")


def test_activate_policy_requires_cover_above_deductible(seeded_engine: Engine) -> None:
    make_insurance_policy(seeded_engine, sum_insured_cents="100.00")
    with pytest.raises(errors.RefusalError) as caught:
        services_insurance.activate_policy(seeded_engine, "pol1", "boss")
    assert caught.value.code == "policy_deductible_exceeds_cover"
    make_insurance_policy(seeded_engine, "pol2", policy_number="HM-2", ends_on="2026-01-01")
    with pytest.raises(errors.RefusalError) as caught:
        services_insurance.activate_policy(seeded_engine, "pol2", "boss")
    assert caught.value.code == "policy_period_inverted"
    make_insurance_policy(seeded_engine, "pol3", policy_number="HM-3")
    assert services_insurance.activate_policy(seeded_engine, "pol3", "boss")["state"] == "active"
    with pytest.raises(errors.RefusalError) as caught:
        services_insurance.activate_policy(seeded_engine, "pol3", "boss")
    assert caught.value.code == "policy_not_draft"


def test_apply_endorsement_moves_limit_and_premium(seeded_engine: Engine) -> None:
    _live_policy(seeded_engine)
    make_policy_endorsement(seeded_engine)
    with pytest.raises(errors.RefusalError) as caught:
        services_insurance.apply_endorsement(seeded_engine, "end1", "boss")
    assert caught.value.code == "endorsement_not_agreed"
    seeded_engine.transition("policy_endorsement", "end1", "agreed", "boss")
    applied = services_insurance.apply_endorsement(seeded_engine, "end1", "boss")
    assert applied["state"] == "applied"
    policy = seeded_engine.show("insurance_policy", "pol1", "boss")
    assert policy["sum_insured_cents"] == 550_000_000
    assert policy["premium_cents"] == 4_350_000


def test_acknowledge_claim_after_notice(seeded_engine: Engine) -> None:
    _live_policy(seeded_engine)
    make_claim_notice(seeded_engine)
    with pytest.raises(errors.RefusalError) as caught:
        services_insurance.acknowledge_claim(seeded_engine, "claim1", "2027-03-15", "boss")
    assert caught.value.code == "claim_ack_before_notice"
    acked = services_insurance.acknowledge_claim(seeded_engine, "claim1", "2027-03-17", "boss")
    assert acked["state"] == "acknowledged"
    with pytest.raises(errors.RefusalError) as caught:
        services_insurance.acknowledge_claim(seeded_engine, "claim1", "2027-03-18", "boss")
    assert caught.value.code == "claim_not_notified"


def test_final_payment_settles_claim(seeded_engine: Engine) -> None:
    _open_claim(seeded_engine)
    make_claim_payment(seeded_engine)
    paid = services_insurance.pay_claim(seeded_engine, "cpay1", "2027-04-01", "boss")
    assert paid["state"] == "paid"
    assert paid["paid_on"] == "2027-04-01"
    assert seeded_engine.show("claim_notice", "claim1", "boss")["state"] == "investigating"
    make_claim_payment(seeded_engine, "cpay2", kind="final", amount_cents="120000.00")
    services_insurance.pay_claim(seeded_engine, "cpay2", "2027-05-01", "boss")
    assert seeded_engine.show("claim_notice", "claim1", "boss")["state"] == "settled"
    with pytest.raises(errors.RefusalError) as caught:
        services_insurance.reverse_payment(seeded_engine, "cpay2", "boss")
    assert caught.value.code == "final_payment_settled"
    reversed_row = services_insurance.reverse_payment(seeded_engine, "cpay1", "boss")
    assert reversed_row["state"] == "reversed"


def test_payments_cannot_exceed_sum_insured(seeded_engine: Engine) -> None:
    _open_claim(seeded_engine)
    make_claim_payment(seeded_engine, amount_cents="6000000.00")
    with pytest.raises(errors.RefusalError) as caught:
        services_insurance.pay_claim(seeded_engine, "cpay1", "2027-04-01", "boss")
    assert caught.value.code == "payments_exceed_cover"
    assert seeded_engine.show("claim_payment", "cpay1", "boss")["state"] == "approved"


def test_claim_outside_policy_period_refused_at_create(seeded_engine: Engine) -> None:
    _live_policy(seeded_engine)
    with pytest.raises(errors.RefusalError) as caught:
        make_claim_notice(seeded_engine, incident_on="2028-06-01", notified_on="2028-06-02")
    assert caught.value.code == "claim_outside_policy_period"
    with pytest.raises(errors.RefusalError) as caught:
        make_insurance_policy(seeded_engine, "pol2")
    assert caught.value.code == "duplicate_policy_number"
