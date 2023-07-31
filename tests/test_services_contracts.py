"""Renewal acceptance and SLA credit application workflows."""

import pytest

from solarline import services_contracts
from solarline.engine import Engine
from solarline.errors import RefusalError
from tests.conftest import RunCli, bootstrap_cli, create
from tests.test_contracts import make_contract


def _renewal(engine: Engine) -> None:
    make_contract(engine)
    engine.transition("service_contract", "sc1", "active", "boss")
    create(
        engine,
        "contract_renewal",
        "cr1",
        contract_id="sc1",
        offered_on="2028-01-15",
        new_ends_on="2029-02-28",
        new_annual_fee_cents="2520.00",
        uplift_bp="500",
    )


def test_accept_renewal_extends_contract(seeded_engine: Engine) -> None:
    _renewal(seeded_engine)
    row = services_contracts.accept_renewal(seeded_engine, "cr1", "boss")
    assert row["ends_on"] == "2029-02-28"
    assert row["annual_fee_cents"] == 252000
    assert seeded_engine.show("contract_renewal", "cr1", "boss")["state"] == "accepted"


def test_accept_renewal_twice_refused(seeded_engine: Engine) -> None:
    _renewal(seeded_engine)
    services_contracts.accept_renewal(seeded_engine, "cr1", "boss")
    with pytest.raises(RefusalError):
        services_contracts.accept_renewal(seeded_engine, "cr1", "boss")


def test_apply_sla_credit(seeded_engine: Engine) -> None:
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
    row = services_contracts.apply_sla_credit(seeded_engine, "sla1", "boss")
    assert row["state"] == "applied"


def test_apply_credit_without_shortfall_refused(seeded_engine: Engine) -> None:
    make_contract(seeded_engine)
    create(
        seeded_engine,
        "sla_credit",
        "sla1",
        contract_id="sc1",
        period_start="2027-03-01",
        period_end="2027-03-31",
        measured_availability_bp="9950",
        target_availability_bp="9900",
        credit_cents="60.00",
        reason="No shortfall",
    )
    seeded_engine.transition("sla_credit", "sla1", "approved", "boss")
    with pytest.raises(RefusalError):
        services_contracts.apply_sla_credit(seeded_engine, "sla1", "boss")


def test_contract_service_commands_cli(run_cli: RunCli) -> None:
    bootstrap_cli(run_cli)
    code, _, err = run_cli("accept-renewal", "missing")
    assert code == 1
    assert "not_found" in err
    code, _, err = run_cli("apply-sla-credit", "missing")
    assert code == 1
    assert "not_found" in err
