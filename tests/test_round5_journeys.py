"""End-to-end community and charging journeys through services."""

import pytest

from solarline import services_charging, services_community
from solarline.engine import Engine
from solarline.errors import DomainError
from tests.conftest import (
    make_allocation_period,
    make_charge_point,
    make_charging_session,
    make_charging_tariff,
    make_community_member,
    make_energy_community,
    make_roaming_partner,
)


def test_community_full_cycle_to_settled(seeded_engine: Engine) -> None:
    make_energy_community(seeded_engine)
    make_community_member(seeded_engine)
    services_community.admit_member(seeded_engine, "member1", "boss")
    services_community.activate_community(seeded_engine, "comm1", "boss")
    make_allocation_period(seeded_engine)
    allocated = services_community.allocate_period(
        seeded_engine, "alloc1", "2027-04-05", "2027-04-19", "boss"
    )
    assert len(allocated["bills"]) == 1
    with pytest.raises(DomainError) as caught:
        services_community.settle_period(seeded_engine, "alloc1", "boss")
    assert caught.value.code == "open_member_bills"
    paid = services_community.pay_member_bill(seeded_engine, "alloc1-member1", "2027-04-10", "boss")
    assert paid["state"] == "paid"
    settled = services_community.settle_period(seeded_engine, "alloc1", "boss")
    assert settled["state"] == "settled"
    with pytest.raises(DomainError):
        services_community.pay_member_bill(seeded_engine, "alloc1-member1", "2027-04-11", "boss")


def test_charging_full_cycle_to_billed(seeded_engine: Engine) -> None:
    make_roaming_partner(seeded_engine)
    make_charging_tariff(seeded_engine)
    services_charging.activate_charging_tariff(seeded_engine, "ctariff1", "boss")
    make_charge_point(seeded_engine)
    activated = services_charging.activate_charge_point(seeded_engine, "cp1", "boss")
    assert activated["state"] == "active"
    make_charging_session(seeded_engine)
    completed = services_charging.complete_session(seeded_engine, "sess1", "ctariff1", "boss")
    assert completed["amount_cents"] == 1852
    billed = services_charging.bill_session(seeded_engine, "sess1", "boss")
    assert billed["state"] == "billed"
    with pytest.raises(DomainError):
        services_charging.bill_session(seeded_engine, "sess1", "boss")
    faulted = services_charging.fault_charge_point(seeded_engine, "cp1", "boss")
    assert faulted["state"] == "faulted"
    restored = services_charging.restore_charge_point(seeded_engine, "cp1", "boss")
    assert restored["state"] == "active"


def test_allocation_refuses_inverted_period_dates(seeded_engine: Engine) -> None:
    make_energy_community(seeded_engine)
    make_community_member(seeded_engine)
    services_community.admit_member(seeded_engine, "member1", "boss")
    services_community.activate_community(seeded_engine, "comm1", "boss")
    make_allocation_period(seeded_engine)
    with pytest.raises(DomainError):
        services_community.allocate_period(
            seeded_engine, "alloc1", "2027-04-19", "2027-04-05", "boss"
        )
    period = seeded_engine.show("allocation_period", "alloc1", "boss")
    assert period["state"] == "draft"


def test_complete_session_refuses_faulted_point(seeded_engine: Engine) -> None:
    make_roaming_partner(seeded_engine)
    make_charging_tariff(seeded_engine)
    services_charging.activate_charging_tariff(seeded_engine, "ctariff1", "boss")
    make_charge_point(seeded_engine)
    services_charging.activate_charge_point(seeded_engine, "cp1", "boss")
    services_charging.fault_charge_point(seeded_engine, "cp1", "boss")
    make_charging_session(seeded_engine)
    with pytest.raises(DomainError):
        services_charging.complete_session(seeded_engine, "sess1", "ctariff1", "boss")
    session = seeded_engine.show("charging_session", "sess1", "boss")
    assert session["state"] == "open"
    assert session["amount_cents"] in (0, None)
