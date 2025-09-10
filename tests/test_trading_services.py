"""Energy trading workflow gates assert outcomes."""

from solarline import services_trading
from solarline.engine import Engine
from tests.conftest import (
    assert_gate,
    make_capacity_bid,
    make_guarantee_of_origin,
    make_imbalance_settlement,
    make_power_purchase_agreement,
)


def test_activate_ppa_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_power_purchase_agreement,
        services_trading.activate_ppa,
        "power_purchase_agreement",
        "r8trading1bad",
        "r8trading1",
        "ppa_terms_invalid",
        "active",
        path=("signed",),
        bad={"ends_on": "2027-01-01"},
        good={"offtaker": "GridCo-2"},
    )


def test_settle_imbalance_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_imbalance_settlement,
        services_trading.settle_imbalance,
        "imbalance_settlement",
        "r8trading2bad",
        "r8trading2",
        "imbalance_implausible",
        "settled",
        path=("calculated",),
        bad={"delivered_mwh": "900"},
        good={"period_start": "2027-08-15"},
    )


def test_issue_guarantee_of_origin_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_guarantee_of_origin,
        services_trading.issue_guarantee_of_origin,
        "guarantee_of_origin",
        "r8trading3bad",
        "r8trading3",
        "guarantee_terms_invalid",
        "issued",
        path=(),
        bad={"expires_on": "2027-01-01"},
        good={"registry_ref": "GO-2027-001-2"},
    )


def test_submit_capacity_bid_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_capacity_bid,
        services_trading.submit_capacity_bid,
        "capacity_bid",
        "r8trading4bad",
        "r8trading4",
        "capacity_bid_over_available",
        "submitted",
        path=(),
        bad={"bid_kw": "900"},
        good={"auction_ref": "CM-2028-2"},
    )
