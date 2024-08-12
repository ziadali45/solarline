"""Allocation bills every active member at their stated share."""

from solarline import reports, services_community
from solarline.engine import Engine
from solarline.store import Store
from tests import conftest as makers


def _two_members(engine: Engine) -> None:
    makers.make_energy_community(engine)
    makers.make_community_member(engine)
    services_community.admit_member(engine, "member1", "boss")
    makers.make_customer(engine, "beta", email="beta@example.com")
    makers.make_community_member(
        engine, "member2", customer_id="beta", shares="15", allocation_bp="600"
    )
    services_community.admit_member(engine, "member2", "boss")
    services_community.activate_community(engine, "comm1", "boss")
    makers.make_allocation_period(engine)


def test_two_member_bills_exact(seeded_engine: Engine) -> None:
    _two_members(seeded_engine)
    result = services_community.allocate_period(
        seeded_engine, "alloc1", "2027-04-05", "2027-04-19", "boss"
    )
    bills = {row["member_id"]: row for row in result["bills"]}
    assert set(bills) == {"member1", "member2"}
    # 18,000 kWh generated; 400 bp is 720 kWh, 600 bp is 1,080 kWh.
    assert bills["member1"]["energy_wh"] == 720_000
    assert bills["member1"]["amount_cents"] == 10_080
    assert bills["member2"]["energy_wh"] == 1_080_000
    assert bills["member2"]["amount_cents"] == 15_120


def test_settle_waits_for_both_members(seeded_engine: Engine) -> None:
    _two_members(seeded_engine)
    services_community.allocate_period(seeded_engine, "alloc1", "2027-04-05", "2027-04-19", "boss")
    services_community.pay_member_bill(seeded_engine, "alloc1-member1", "2027-04-10", "boss")
    period = seeded_engine.show("allocation_period", "alloc1", "boss")
    assert period["state"] == "allocated"
    services_community.pay_member_bill(seeded_engine, "alloc1-member2", "2027-04-11", "boss")
    settled = services_community.settle_period(seeded_engine, "alloc1", "boss")
    assert settled["state"] == "settled"


def test_books_total_two_members(seeded_engine: Engine, store: Store) -> None:
    _two_members(seeded_engine)
    services_community.allocate_period(seeded_engine, "alloc1", "2027-04-05", "2027-04-19", "boss")
    community = reports.run_report(store, seeded_engine.catalog, "communities", "2027-04-20")
    row = community["communities"][0]
    assert row["active_members"] == 2
    assert row["allocated_bp"] == 1000
    assert row["unallocated_bp"] == 9000
    allocation = reports.run_report(store, seeded_engine.catalog, "allocations", "2027-04-20")
    period = allocation["periods"][0]
    assert period["bills"] == 2
    assert period["billed_wh"] == 1_800_000
    assert period["billed_cents"] == 25_200
    assert allocation["open_bills"] == 2
    assert allocation["open_cents"] == 25_200
