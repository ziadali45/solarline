"""Round-five sweeps are idempotent and diary surfaces due items."""

from solarline import reports, services_charging, services_community, services_sweeps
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


def _seed_bill(engine: Engine) -> None:
    make_energy_community(engine)
    make_community_member(engine)
    services_community.admit_member(engine, "member1", "boss")
    services_community.activate_community(engine, "comm1", "boss")
    make_allocation_period(engine)
    services_community.allocate_period(engine, "alloc1", "2027-04-05", "2027-04-19", "boss")


def test_overdue_member_bills_sweep_idempotent(seeded_engine: Engine) -> None:
    _seed_bill(seeded_engine)
    first = services_sweeps.overdue_member_bills(seeded_engine, "2027-04-20", "boss")
    assert first == {"as_of": "2027-04-20", "overdue": 1}
    bill = seeded_engine.show("member_bill", "alloc1-member1", "boss")
    assert bill["state"] == "overdue"
    second = services_sweeps.overdue_member_bills(seeded_engine, "2027-04-20", "boss")
    assert second["overdue"] == 0
    early = services_sweeps.overdue_member_bills(seeded_engine, "2027-04-19", "boss")
    assert early["overdue"] == 0


def test_expire_charging_tariffs_sweep(seeded_engine: Engine) -> None:
    make_roaming_partner(seeded_engine)
    make_charging_tariff(seeded_engine)
    services_charging.activate_charging_tariff(seeded_engine, "ctariff1", "boss")
    before = services_sweeps.expire_charging_tariffs(seeded_engine, "2027-12-31", "boss")
    assert before["expired"] == 0
    after = services_sweeps.expire_charging_tariffs(seeded_engine, "2028-01-01", "boss")
    assert after["expired"] == 1
    tariff = seeded_engine.show("charging_tariff", "ctariff1", "boss")
    assert tariff["state"] == "expired"
    again = services_sweeps.expire_charging_tariffs(seeded_engine, "2028-01-02", "boss")
    assert again["expired"] == 0


def test_flag_stale_open_sessions_opens_one_task(seeded_engine: Engine) -> None:
    make_charge_point(seeded_engine)
    make_charging_session(seeded_engine)
    same_day = services_sweeps.flag_stale_open_sessions(seeded_engine, "2027-03-10", "boss")
    assert same_day == {"as_of": "2027-03-10", "stale": 0, "tasks_opened": 0}
    first = services_sweeps.flag_stale_open_sessions(seeded_engine, "2027-03-12", "boss")
    assert first["stale"] == 1
    assert first["tasks_opened"] == 1
    task = seeded_engine.show("task", "stale-sess1", "boss")
    assert "sess1" in str(task["title"])
    second = services_sweeps.flag_stale_open_sessions(seeded_engine, "2027-03-12", "boss")
    assert second["tasks_opened"] == 0


def test_diary_surfaces_community_and_charging_items(seeded_engine: Engine, store: Store) -> None:
    _seed_bill(seeded_engine)
    make_roaming_partner(seeded_engine)
    make_charging_tariff(seeded_engine)
    services_charging.activate_charging_tariff(seeded_engine, "ctariff1", "boss")
    book = reports.run_report(store, seeded_engine.catalog, "diary", "2027-04-20")
    entities = {(row["entity"], row["id"]) for row in book["items"]}
    assert ("member_bill", "alloc1-member1") in entities
    later = reports.run_report(store, seeded_engine.catalog, "diary", "2028-01-01")
    later_entities = {(row["entity"], row["id"]) for row in later["items"]}
    assert ("charging_tariff", "ctariff1") in later_entities
