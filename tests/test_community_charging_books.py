"""Community and charging books and checks assert outcome values."""

from solarline import checks, reports, services_charging, services_community
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    make_allocation_period,
    make_charge_point,
    make_charging_session,
    make_charging_tariff,
    make_community_member,
    make_energy_community,
    make_roaming_partner,
)


def _seed_community(engine: Engine) -> None:
    make_energy_community(engine)
    make_community_member(engine)
    services_community.admit_member(engine, "member1", "boss")
    services_community.activate_community(engine, "comm1", "boss")
    make_allocation_period(engine)
    services_community.allocate_period(engine, "alloc1", "2027-04-05", "2027-04-19", "boss")


def _seed_charging(engine: Engine) -> None:
    make_charge_point(engine)
    services_charging.activate_charge_point(engine, "cp1", "boss")
    make_roaming_partner(engine)
    make_charging_tariff(engine)
    services_charging.activate_charging_tariff(engine, "ctariff1", "boss")
    make_charging_session(engine)
    services_charging.complete_session(engine, "sess1", "ctariff1", "boss")


def test_community_book_counts_members_and_cover(seeded_engine: Engine, store: Store) -> None:
    _seed_community(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "communities", "2027-04-20")
    assert book["community_count"] == 1
    assert book["active_communities"] == 1
    assert book["capacity_w"] == 250_000
    row = book["communities"][0]
    assert row["active_members"] == 1
    assert row["shares"] == 10
    assert row["allocated_bp"] == 400
    assert row["unallocated_bp"] == 9_600


def test_allocation_book_bills_and_overdue(seeded_engine: Engine, store: Store) -> None:
    _seed_community(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "allocations", "2027-04-20")
    assert book["open_bills"] == 1
    assert book["open_cents"] == 10_080
    assert [row["id"] for row in book["overdue_bills"]] == ["alloc1-member1"]
    period = book["periods"][0]
    assert period["bills"] == 1
    assert period["billed_wh"] == 720_000
    assert period["allocation_rate_bp"] == 9_500
    assert period["over_allocated"] is False


def test_charging_book_availability_and_energy(seeded_engine: Engine, store: Store) -> None:
    _seed_charging(seeded_engine)
    make_charge_point(seeded_engine, "cp2", code="CP-02", rated_w="11000")
    book = reports.run_report(store, seeded_engine.catalog, "charging", "2027-04-20")
    assert book["point_count"] == 2
    assert book["active_points"] == 1
    assert book["faulted_points"] == 0
    assert book["rated_w"] == 33_000
    assert book["availability_bp"] == 5_000
    assert book["open_sessions"] == []
    live = [row for row in book["charge_points"] if row["id"] == "cp1"][0]
    assert live["sessions"] == 1
    assert live["energy_wh"] == 38_500
    assert live["amount_cents"] == 1852


def test_roaming_book_partners_and_expired_tariffs(seeded_engine: Engine, store: Store) -> None:
    _seed_charging(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "roaming", "2028-01-15")
    assert book["partner_count"] == 1
    assert book["active_partners"] == 0
    partner = book["partners"][0]
    assert partner["active_tariffs"] == 1
    assert partner["cheapest_cents_per_kwh"] == 45
    assert [row["id"] for row in book["expired_but_active_tariffs"]] == ["ctariff1"]


def test_round5_checks_pass_on_consistent_records(seeded_engine: Engine, store: Store) -> None:
    _seed_community(seeded_engine)
    _seed_charging(seeded_engine)
    result = checks.run_checks(store, "2027-04-20")
    round5 = {
        "allocation_exceeds_generation",
        "allocation_period_inverted",
        "member_allocation_oversubscribed",
        "member_bill_due_before_issue",
        "paid_member_bill_without_day",
        "active_charge_point_unrated",
        "charging_tariff_period_inverted",
        "billed_session_without_energy",
    }
    statuses = {row["check"]: row["status"] for row in result["checks"]}
    assert round5 <= set(statuses)
    assert all(statuses[name] == "pass" for name in round5)


def test_round5_checks_catch_planted_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_community(seeded_engine)
    with store.transaction():
        store.update_row("allocation_period", "alloc1", {"allocated_wh": 99_000_000})
    result = checks.run_checks(store, "2027-04-20")
    failed = {row["check"] for row in result["checks"] if row["status"] == "fail"}
    assert "allocation_exceeds_generation" in failed
