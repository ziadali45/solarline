"""Round-five service refusals leave records unchanged."""

import pytest

from solarline import errors, services_charging, services_community
from solarline.engine import Engine
from tests import conftest as makers


def test_admit_refuses_oversubscription(seeded_engine: Engine) -> None:
    makers.make_energy_community(seeded_engine)
    makers.make_community_member(seeded_engine, allocation_bp="10000")
    services_community.admit_member(seeded_engine, "member1", "boss")
    makers.make_customer(seeded_engine, "beta", email="beta@example.com")
    makers.make_community_member(seeded_engine, "member2", customer_id="beta", allocation_bp="1")
    with pytest.raises(errors.DomainError):
        services_community.admit_member(seeded_engine, "member2", "boss")
    row = seeded_engine.show("community_member", "member2", "boss")
    assert row["state"] == "applicant"


def test_pay_refuses_before_issue(seeded_engine: Engine) -> None:
    makers.seed_allocated_community(seeded_engine)
    with pytest.raises(errors.DomainError):
        services_community.pay_member_bill(seeded_engine, "alloc1-member1", "2027-04-01", "boss")
    bill = seeded_engine.show("member_bill", "alloc1-member1", "boss")
    assert bill["state"] == "issued"
    assert bill["paid_on"] is None


def test_activate_point_refuses_unrated(seeded_engine: Engine) -> None:
    makers.make_charge_point(seeded_engine, rated_w="0")
    with pytest.raises(errors.DomainError):
        services_charging.activate_charge_point(seeded_engine, "cp1", "boss")
    point = seeded_engine.show("charge_point", "cp1", "boss")
    assert point["state"] != "active"


def test_fault_refuses_busy_point(seeded_engine: Engine) -> None:
    makers.make_charge_point(seeded_engine)
    services_charging.activate_charge_point(seeded_engine, "cp1", "boss")
    makers.make_charging_session(seeded_engine)
    with pytest.raises(errors.DomainError) as caught:
        services_charging.fault_charge_point(seeded_engine, "cp1", "boss")
    assert caught.value.code == "charge_point_busy"
    point = seeded_engine.show("charge_point", "cp1", "boss")
    assert point["state"] == "active"


def test_restore_refuses_healthy_point(seeded_engine: Engine) -> None:
    makers.make_charge_point(seeded_engine)
    services_charging.activate_charge_point(seeded_engine, "cp1", "boss")
    with pytest.raises(errors.DomainError):
        services_charging.restore_charge_point(seeded_engine, "cp1", "boss")
    point = seeded_engine.show("charge_point", "cp1", "boss")
    assert point["state"] == "active"


def test_tariff_activation_refuses_inverted_period(seeded_engine: Engine) -> None:
    makers.make_roaming_partner(seeded_engine)
    makers.make_charging_tariff(seeded_engine, valid_from="2027-12-31", valid_until="2027-01-01")
    with pytest.raises(errors.DomainError):
        services_charging.activate_charging_tariff(seeded_engine, "ctariff1", "boss")
    tariff = seeded_engine.show("charging_tariff", "ctariff1", "boss")
    assert tariff["state"] == "draft"
