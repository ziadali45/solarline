"""Service contracts, SLA credits, guarantees and renewals."""

import pytest

from solarline.engine import Engine
from solarline.errors import InputError, PermissionDeniedError, RefusalError
from tests.conftest import create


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
    with pytest.raises((InputError, RefusalError)):
        seeded_engine.update("service_contract", "sc1", {"site_id": "elsewhere"}, "boss")


def test_contract_bad_tier_and_bp_refused(seeded_engine: Engine) -> None:
    with pytest.raises(InputError):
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
    with pytest.raises(InputError):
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
    create(
        seeded_engine,
        "sla_credit",
        "sla1",
        contract_id="sc1",
        period_start="2027-03-01",
        period_end="2027-03-31",
        measured_availability_bp="9750",
        target_availability_bp="9900",
        credit_cents="60.00",
        reason="Outage",
    )
    seeded_engine.transition("sla_credit", "sla1", "approved", "boss")
    row = seeded_engine.transition("sla_credit", "sla1", "applied", "boss")
    assert row["credit_cents"] == 6000


def test_guarantee_and_renewal(seeded_engine: Engine) -> None:
    make_contract(seeded_engine)
    create(
        seeded_engine,
        "performance_guarantee",
        "pg1",
        contract_id="sc1",
        guaranteed_yield_wh="11000000",
        measurement_years="1",
        shortfall_rate_bp="5000",
        cap_cents="1000.00",
        assessed_on="2028-03-01",
    )
    seeded_engine.transition("performance_guarantee", "pg1", "measuring", "boss")
    seeded_engine.transition("performance_guarantee", "pg1", "shortfall", "boss")
    assert seeded_engine.transition("performance_guarantee", "pg1", "settled", "boss")["state"]
    create(
        seeded_engine,
        "contract_renewal",
        "cr1",
        contract_id="sc1",
        offered_on="2028-01-15",
        new_ends_on="2029-02-28",
        new_annual_fee_cents="2520.00",
        uplift_bp="500",
    )
    assert seeded_engine.transition("contract_renewal", "cr1", "accepted", "boss")["state"]


def test_contract_unknown_customer_refused(seeded_engine: Engine) -> None:
    with pytest.raises((InputError, RefusalError)):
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
    with pytest.raises(PermissionDeniedError):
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
