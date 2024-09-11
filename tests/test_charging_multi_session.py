"""Charging books total sessions; tariffs supersede by name."""

from solarline import reports, services_charging
from solarline.engine import Engine
from solarline.store import Store
from tests import conftest as makers


def _live_point(engine: Engine) -> None:
    makers.make_roaming_partner(engine)
    makers.make_charging_tariff(engine)
    services_charging.activate_charging_tariff(engine, "ctariff1", "boss")
    makers.make_charge_point(engine)
    services_charging.activate_charge_point(engine, "cp1", "boss")


def test_two_sessions_book_totals(seeded_engine: Engine, store: Store) -> None:
    _live_point(seeded_engine)
    makers.make_charging_session(seeded_engine)
    first = services_charging.complete_session(seeded_engine, "sess1", "ctariff1", "boss")
    assert first["amount_cents"] == 1852
    services_charging.bill_session(seeded_engine, "sess1", "boss")
    makers.make_charging_session(
        seeded_engine,
        "sess2",
        started_on="2027-03-11",
        energy_wh="20000",
        idle_minutes="0",
    )
    second = services_charging.complete_session(seeded_engine, "sess2", "ctariff1", "boss")
    # 20 kWh at 45 cents/kWh, no idle time.
    assert second["amount_cents"] == 900
    book = reports.run_report(store, seeded_engine.catalog, "charging", "2027-04-20")
    point = book["charge_points"][0]
    assert point["sessions"] == 2
    assert point["energy_wh"] == 58_500
    assert point["idle_minutes"] == 12
    assert point["amount_cents"] == 2752
    assert book["availability_bp"] == 10_000
    assert book["open_sessions"] == []


def test_tariff_supersession_keeps_one_active(seeded_engine: Engine, store: Store) -> None:
    _live_point(seeded_engine)
    makers.make_charging_tariff(
        seeded_engine,
        "ctariff2",
        price_cents_per_kwh="0.50",
        valid_from="2027-07-01",
        valid_until="2028-06-30",
    )
    services_charging.activate_charging_tariff(seeded_engine, "ctariff2", "boss")
    old = seeded_engine.show("charging_tariff", "ctariff1", "boss")
    new = seeded_engine.show("charging_tariff", "ctariff2", "boss")
    assert old["state"] == "superseded"
    assert new["state"] == "active"
    book = reports.run_report(store, seeded_engine.catalog, "roaming", "2027-04-20")
    partner = book["partners"][0]
    assert partner["active_tariffs"] == 1
    assert partner["cheapest_cents_per_kwh"] == 50
    assert partner["latest_valid_until"] == "2028-06-30"


def test_faulted_point_availability(seeded_engine: Engine, store: Store) -> None:
    _live_point(seeded_engine)
    makers.make_charge_point(seeded_engine, "cp2", code="CP-02")
    services_charging.activate_charge_point(seeded_engine, "cp2", "boss")
    services_charging.fault_charge_point(seeded_engine, "cp2", "boss")
    book = reports.run_report(store, seeded_engine.catalog, "charging", "2027-04-20")
    assert book["point_count"] == 2
    assert book["active_points"] == 1
    assert book["faulted_points"] == 1
    assert book["availability_bp"] == 5000
    assert book["rated_w"] == 44_000
