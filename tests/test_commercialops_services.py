"""Commercial operations workflow gates assert outcomes."""

from solarline import services_commercialops
from solarline.engine import Engine
from tests.conftest import (
    assert_refusal,
    make_framework_agreement,
    make_price_review,
    make_rebate_claim,
    make_tender_bid,
)


def test_submit_tender_bid_gate(seeded_engine: Engine) -> None:
    make_tender_bid(seeded_engine, "r8commercialops1bad", bid_cents="700000.00")
    with assert_refusal("bid_below_floor"):
        services_commercialops.submit_tender_bid(seeded_engine, "r8commercialops1bad", "boss")
    make_tender_bid(seeded_engine, "r8commercialops1", tender_ref="TND-5-2")
    done = services_commercialops.submit_tender_bid(seeded_engine, "r8commercialops1", "boss")
    assert done["state"] == "submitted"


def test_activate_framework_gate(seeded_engine: Engine) -> None:
    make_framework_agreement(seeded_engine, "r8commercialops2bad", committed_cents="6000000.00")
    with assert_refusal("framework_over_ceiling"):
        services_commercialops.activate_framework(seeded_engine, "r8commercialops2bad", "boss")
    make_framework_agreement(seeded_engine, "r8commercialops2", framework_ref="FW-9-2")
    done = services_commercialops.activate_framework(seeded_engine, "r8commercialops2", "boss")
    assert done["state"] == "active"


def test_submit_rebate_claim_gate(seeded_engine: Engine) -> None:
    make_rebate_claim(seeded_engine, "r8commercialops3bad", claimed_cents="90000.00")
    with assert_refusal("rebate_over_eligible"):
        services_commercialops.submit_rebate_claim(seeded_engine, "r8commercialops3bad", "boss")
    make_rebate_claim(seeded_engine, "r8commercialops3", scheme="volume_rebate-2")
    done = services_commercialops.submit_rebate_claim(seeded_engine, "r8commercialops3", "boss")
    assert done["state"] == "submitted"


def test_agree_price_review_gate(seeded_engine: Engine) -> None:
    make_price_review(seeded_engine, "r8commercialops4bad", increase_bp="900")
    with assert_refusal("price_increase_over_cap"):
        services_commercialops.agree_price_review(seeded_engine, "r8commercialops4bad", "boss")
    make_price_review(seeded_engine, "r8commercialops4", effective_on="2027-08-15")
    done = services_commercialops.agree_price_review(seeded_engine, "r8commercialops4", "boss")
    assert done["state"] == "agreed"
