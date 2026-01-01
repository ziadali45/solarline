"""Service contracts, SLA credits, guarantees and renewals."""

import pytest

from solarline import errors
from solarline.engine import Engine
from tests.conftest import (
    assert_input_error,
    create,
    make_contract_renewal,
    make_performance_guarantee,
    make_sla_credit,
)


def make_contract(engine: Engine, contract_id: str = "sc1") -> None:
    create(
        engine,
        "service_contract",
        contract_id,
        customer_id="acme",
        site_id="site1",
        tier="premium",
        annual_fee_cents="2400.00",
        starts_on="2027-03-01",
        ends_on="2028-02-29",
        response_hours="24",
        availability_target_bp="9900",
        included_visits="2",
        auto_renew="true",
    )


def test_contract_lifecycle_and_readonly_site(seeded_engine: Engine) -> None:
    make_contract(seeded_engine)
    row = seeded_engine.transition("service_contract", "sc1", "active", "boss")
    assert row["state"] == "active"
    assert row["annual_fee_cents"] == 240000
    with pytest.raises((errors.InputError, errors.RefusalError)):
        seeded_engine.update("service_contract", "sc1", {"site_id": "elsewhere"}, "boss")


def test_contract_bad_tier_and_bp_refused(seeded_engine: Engine) -> None:
    with assert_input_error():
        create(
            seeded_engine,
            "service_contract",
            "scx",
            customer_id="acme",
            site_id="site1",
            tier="gold",
            annual_fee_cents="1.00",
            starts_on="2027-03-01",
            ends_on="2028-03-01",
            response_hours="24",
            availability_target_bp="9900",
            included_visits="0",
            auto_renew="false",
        )
    with assert_input_error():
        create(
            seeded_engine,
            "service_contract",
            "scy",
            customer_id="acme",
            site_id="site1",
            tier="standard",
            annual_fee_cents="1.00",
            starts_on="2027-03-01",
            ends_on="2028-03-01",
            response_hours="24",
            availability_target_bp="10001",
            included_visits="0",
            auto_renew="false",
        )


def test_sla_credit_flow(seeded_engine: Engine) -> None:
    make_contract(seeded_engine)
    make_sla_credit(seeded_engine, "sla1")
    seeded_engine.transition("sla_credit", "sla1", "approved", "boss")
    row = seeded_engine.transition("sla_credit", "sla1", "applied", "boss")
    assert row["credit_cents"] == 6000


def test_guarantee_and_renewal(seeded_engine: Engine) -> None:
    make_contract(seeded_engine)
    make_performance_guarantee(seeded_engine, "pg1")
    seeded_engine.transition("performance_guarantee", "pg1", "measuring", "boss")
    seeded_engine.transition("performance_guarantee", "pg1", "shortfall", "boss")
    assert seeded_engine.transition("performance_guarantee", "pg1", "settled", "boss")["state"]
    make_contract_renewal(seeded_engine, "cr1", offered_on="2028-01-15")
    assert seeded_engine.transition("contract_renewal", "cr1", "accepted", "boss")["state"]


def test_contract_unknown_customer_refused(seeded_engine: Engine) -> None:
    with pytest.raises((errors.InputError, errors.RefusalError)):
        create(
            seeded_engine,
            "service_contract",
            "scz",
            customer_id="ghost",
            site_id="site1",
            tier="standard",
            annual_fee_cents="1.00",
            starts_on="2027-03-01",
            ends_on="2028-03-01",
            response_hours="48",
            availability_target_bp="9800",
            included_visits="1",
            auto_renew="false",
        )


def test_viewer_cannot_create_contract(seeded_engine: Engine) -> None:
    create(seeded_engine, "staff", "vic", full_name="Vic", role="viewer", email="vic@example.com")
    with pytest.raises(errors.PermissionDeniedError):
        seeded_engine.create(
            "service_contract",
            "scv",
            {
                "customer_id": "acme",
                "site_id": "site1",
                "tier": "standard",
                "annual_fee_cents": "1.00",
                "starts_on": "2027-03-01",
                "ends_on": "2028-03-01",
                "response_hours": "48",
                "availability_target_bp": "9800",
                "included_visits": "1",
                "auto_renew": "false",
            },
            "vic",
        )
