"""Energy trading workflow gates assert outcomes."""

from solarline import services_trading
from solarline.engine import Engine
from tests.conftest import (
    assert_refusal,
    make_capacity_bid,
    make_guarantee_of_origin,
    make_imbalance_settlement,
    make_power_purchase_agreement,
)


def test_activate_ppa_gate(seeded_engine: Engine) -> None:
    make_power_purchase_agreement(seeded_engine, "r8trading1bad", ends_on="2027-01-01")
    seeded_engine.transition("power_purchase_agreement", "r8trading1bad", "signed", "boss")
    with assert_refusal("ppa_terms_invalid"):
        services_trading.activate_ppa(seeded_engine, "r8trading1bad", "boss")
    make_power_purchase_agreement(seeded_engine, "r8trading1", offtaker="GridCo-2")
    seeded_engine.transition("power_purchase_agreement", "r8trading1", "signed", "boss")
    done = services_trading.activate_ppa(seeded_engine, "r8trading1", "boss")
    assert done["state"] == "active"


def test_settle_imbalance_gate(seeded_engine: Engine) -> None:
    make_imbalance_settlement(seeded_engine, "r8trading2bad", delivered_mwh="900")
    seeded_engine.transition("imbalance_settlement", "r8trading2bad", "calculated", "boss")
    with assert_refusal("imbalance_implausible"):
        services_trading.settle_imbalance(seeded_engine, "r8trading2bad", "boss")
    make_imbalance_settlement(seeded_engine, "r8trading2", period_start="2027-08-15")
    seeded_engine.transition("imbalance_settlement", "r8trading2", "calculated", "boss")
    done = services_trading.settle_imbalance(seeded_engine, "r8trading2", "boss")
    assert done["state"] == "settled"


def test_issue_guarantee_of_origin_gate(seeded_engine: Engine) -> None:
    make_guarantee_of_origin(seeded_engine, "r8trading3bad", expires_on="2027-01-01")
    with assert_refusal("guarantee_terms_invalid"):
        services_trading.issue_guarantee_of_origin(seeded_engine, "r8trading3bad", "boss")
    make_guarantee_of_origin(seeded_engine, "r8trading3", registry_ref="GO-2027-001-2")
    done = services_trading.issue_guarantee_of_origin(seeded_engine, "r8trading3", "boss")
    assert done["state"] == "issued"


def test_submit_capacity_bid_gate(seeded_engine: Engine) -> None:
    make_capacity_bid(seeded_engine, "r8trading4bad", bid_kw="900")
    with assert_refusal("capacity_bid_over_available"):
        services_trading.submit_capacity_bid(seeded_engine, "r8trading4bad", "boss")
    make_capacity_bid(seeded_engine, "r8trading4", auction_ref="CM-2028-2")
    done = services_trading.submit_capacity_bid(seeded_engine, "r8trading4", "boss")
    assert done["state"] == "submitted"
