"""Community workflows: admission fits the whole, allocation bills shares."""

from solarline import services_community
from solarline.engine import Engine
from tests.conftest import (
    assert_refusal,
    make_allocation_period,
    make_community_member,
    make_customer,
    make_energy_community,
)


def _active_community(engine: Engine) -> None:
    make_energy_community(engine)
    make_community_member(engine)
    services_community.admit_member(engine, "member1", "boss")
    services_community.activate_community(engine, "comm1", "boss")


def test_activate_requires_active_member(seeded_engine: Engine) -> None:
    make_energy_community(seeded_engine)
    with assert_refusal("community_without_members"):
        services_community.activate_community(seeded_engine, "comm1", "boss")
    make_community_member(seeded_engine)
    services_community.admit_member(seeded_engine, "member1", "boss")
    active = services_community.activate_community(seeded_engine, "comm1", "boss")
    assert active["state"] == "active"
    with assert_refusal("community_not_forming"):
        services_community.activate_community(seeded_engine, "comm1", "boss")


def test_admission_refuses_oversubscribed_allocation(seeded_engine: Engine) -> None:
    make_energy_community(seeded_engine)
    make_community_member(seeded_engine, allocation_bp="6000")
    services_community.admit_member(seeded_engine, "member1", "boss")
    make_customer(seeded_engine, "globex", email="ops@globex.example")
    make_community_member(seeded_engine, "member2", customer_id="globex", allocation_bp="5000")
    with assert_refusal("allocation_oversubscribed"):
        services_community.admit_member(seeded_engine, "member2", "boss")
    assert seeded_engine.show("community_member", "member2", "boss")["state"] == "applicant"


def test_admission_exact_whole_fits(seeded_engine: Engine) -> None:
    make_energy_community(seeded_engine)
    make_community_member(seeded_engine, allocation_bp="6000")
    services_community.admit_member(seeded_engine, "member1", "boss")
    make_customer(seeded_engine, "globex", email="ops@globex.example")
    make_community_member(seeded_engine, "member2", customer_id="globex", allocation_bp="4000")
    admitted = services_community.admit_member(seeded_engine, "member2", "boss")
    assert admitted["state"] == "active"
    with assert_refusal("member_not_applicant"):
        services_community.admit_member(seeded_engine, "member2", "boss")


def test_allocate_bills_member_share_exactly(seeded_engine: Engine) -> None:
    _active_community(seeded_engine)
    make_allocation_period(seeded_engine)
    result = services_community.allocate_period(
        seeded_engine, "alloc1", "2027-04-05", "2027-04-19", "boss"
    )
    # 18,000 kWh generated, member share 400 bp = 720 kWh at 14 cents.
    assert result["billed_wh"] == 720_000
    assert result["unallocated_wh"] == 18_000_000 - 720_000
    assert result["billed_cents"] == 10_080
    bill = seeded_engine.show("member_bill", "alloc1-member1", "boss")
    assert bill["energy_wh"] == 720_000
    assert bill["amount_cents"] == 10_080
    assert bill["state"] == "issued"
    period = seeded_engine.show("allocation_period", "alloc1", "boss")
    assert period["state"] == "allocated"


def test_allocate_refuses_over_allocation_and_inversion(seeded_engine: Engine) -> None:
    _active_community(seeded_engine)
    make_allocation_period(seeded_engine, allocated_wh="18000001")
    with assert_refusal("allocation_exceeds_generation"):
        services_community.allocate_period(
            seeded_engine, "alloc1", "2027-04-05", "2027-04-19", "boss"
        )
    make_allocation_period(
        seeded_engine,
        "alloc2",
        period_start="2027-04-01",
        period_end="2027-03-01",
        allocated_wh="0",
    )
    with assert_refusal("period_inverted"):
        services_community.allocate_period(
            seeded_engine, "alloc2", "2027-04-05", "2027-04-19", "boss"
        )
    with assert_refusal("bill_due_before_issue"):
        services_community.allocate_period(
            seeded_engine, "alloc2", "2027-04-19", "2027-04-05", "boss"
        )


def test_settle_waits_for_open_bills_then_pays(seeded_engine: Engine) -> None:
    _active_community(seeded_engine)
    make_allocation_period(seeded_engine)
    services_community.allocate_period(seeded_engine, "alloc1", "2027-04-05", "2027-04-19", "boss")
    with assert_refusal("period_open_bills"):
        services_community.settle_period(seeded_engine, "alloc1", "boss")
    with assert_refusal("paid_before_issue"):
        services_community.pay_member_bill(seeded_engine, "alloc1-member1", "2027-04-01", "boss")
    paid = services_community.pay_member_bill(seeded_engine, "alloc1-member1", "2027-04-12", "boss")
    assert paid["state"] == "paid"
    assert paid["paid_on"] == "2027-04-12"
    with assert_refusal("bill_not_open"):
        services_community.pay_member_bill(seeded_engine, "alloc1-member1", "2027-04-13", "boss")
    settled = services_community.settle_period(seeded_engine, "alloc1", "boss")
    assert settled["state"] == "settled"
    with assert_refusal("period_not_allocated"):
        services_community.settle_period(seeded_engine, "alloc1", "boss")
