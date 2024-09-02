"""Charging workflows: priced sessions, busy bays and tariff succession."""

import pytest

from solarline import errors, services_charging
from solarline.engine import Engine
from tests.conftest import (
    make_charge_point,
    make_charging_session,
    make_charging_tariff,
    make_roaming_partner,
)


def _live_point_and_tariff(engine: Engine) -> None:
    make_charge_point(engine)
    services_charging.activate_charge_point(engine, "cp1", "boss")
    make_roaming_partner(engine)
    make_charging_tariff(engine)
    services_charging.activate_charging_tariff(engine, "ctariff1", "boss")


def test_activate_charge_point_requires_rating(seeded_engine: Engine) -> None:
    make_charge_point(seeded_engine, rated_w="0")
    with pytest.raises(errors.RefusalError) as caught:
        services_charging.activate_charge_point(seeded_engine, "cp1", "boss")
    assert caught.value.code == "charge_point_unrated"
    make_charge_point(seeded_engine, "cp2", code="CP-02")
    active = services_charging.activate_charge_point(seeded_engine, "cp2", "boss")
    assert active["state"] == "active"
    with pytest.raises(errors.RefusalError) as caught:
        services_charging.activate_charge_point(seeded_engine, "cp2", "boss")
    assert caught.value.code == "charge_point_not_planned"


def test_complete_session_prices_energy_and_idle_exactly(seeded_engine: Engine) -> None:
    _live_point_and_tariff(seeded_engine)
    make_charging_session(seeded_engine)
    completed = services_charging.complete_session(seeded_engine, "sess1", "ctariff1", "boss")
    # 38.5 kWh at 45 cents = 1732 cents truncated; 12 idle minutes
    # at 600 cents/hour = 120 cents. Total 1852.
    assert completed["amount_cents"] == 1852
    assert completed["state"] == "completed"
    billed = services_charging.bill_session(seeded_engine, "sess1", "boss")
    assert billed["state"] == "billed"
    with pytest.raises(errors.RefusalError) as caught:
        services_charging.bill_session(seeded_engine, "sess1", "boss")
    assert caught.value.code == "session_not_completed"
    with pytest.raises(errors.RefusalError) as caught:
        services_charging.complete_session(seeded_engine, "sess1", "ctariff1", "boss")
    assert caught.value.code == "session_not_open"


def test_complete_session_refuses_draft_tariff(seeded_engine: Engine) -> None:
    make_charge_point(seeded_engine)
    services_charging.activate_charge_point(seeded_engine, "cp1", "boss")
    make_roaming_partner(seeded_engine)
    make_charging_tariff(seeded_engine)
    make_charging_session(seeded_engine)
    with pytest.raises(errors.RefusalError) as caught:
        services_charging.complete_session(seeded_engine, "sess1", "ctariff1", "boss")
    assert caught.value.code == "tariff_not_active"
    assert seeded_engine.show("charging_session", "sess1", "boss")["state"] == "open"


def test_fault_refuses_busy_point_then_restores(seeded_engine: Engine) -> None:
    _live_point_and_tariff(seeded_engine)
    make_charging_session(seeded_engine)
    with pytest.raises(errors.RefusalError) as caught:
        services_charging.fault_charge_point(seeded_engine, "cp1", "boss")
    assert caught.value.code == "charge_point_busy"
    services_charging.complete_session(seeded_engine, "sess1", "ctariff1", "boss")
    faulted = services_charging.fault_charge_point(seeded_engine, "cp1", "boss")
    assert faulted["state"] == "faulted"
    with pytest.raises(errors.RefusalError) as caught:
        services_charging.fault_charge_point(seeded_engine, "cp1", "boss")
    assert caught.value.code == "charge_point_not_active"
    restored = services_charging.restore_charge_point(seeded_engine, "cp1", "boss")
    assert restored["state"] == "active"
    with pytest.raises(errors.RefusalError) as caught:
        services_charging.restore_charge_point(seeded_engine, "cp1", "boss")
    assert caught.value.code == "charge_point_not_faulted"


def test_tariff_activation_supersedes_namesake(seeded_engine: Engine) -> None:
    make_roaming_partner(seeded_engine)
    make_charging_tariff(seeded_engine)
    services_charging.activate_charging_tariff(seeded_engine, "ctariff1", "boss")
    make_charging_tariff(
        seeded_engine, "ctariff2", price_cents_per_kwh="0.50", valid_from="2027-07-01"
    )
    active = services_charging.activate_charging_tariff(seeded_engine, "ctariff2", "boss")
    assert active["state"] == "active"
    assert seeded_engine.show("charging_tariff", "ctariff1", "boss")["state"] == "superseded"
    with pytest.raises(errors.RefusalError) as caught:
        services_charging.activate_charging_tariff(seeded_engine, "ctariff2", "boss")
    assert caught.value.code == "tariff_not_draft"
    make_charging_tariff(
        seeded_engine,
        "ctariff3",
        name="Inverted",
        valid_from="2027-12-31",
        valid_until="2027-01-01",
    )
    with pytest.raises(errors.RefusalError) as caught:
        services_charging.activate_charging_tariff(seeded_engine, "ctariff3", "boss")
    assert caught.value.code == "tariff_period_inverted"
