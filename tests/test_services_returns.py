"""Returns workflow: assessment gates approval, shipment, settlement."""

import pytest

from solarline import services_returns
from solarline.engine import Engine
from solarline.errors import RefusalError
from tests.conftest import RunCli, create, make_claim_assessment, make_warranty


def _seed_rma(engine: Engine) -> None:
    make_warranty(engine, starts_on="2027-02-12", expires_on="2052-02-12")
    create(
        engine,
        "rma",
        "rma1",
        warranty_id="w1",
        fault_summary="Cracked",
        raised_on="2027-04-01",
        claim_value_cents="100.00",
    )


def test_approve_ship_settle_round_trip(seeded_engine: Engine) -> None:
    _seed_rma(seeded_engine)
    make_claim_assessment(seeded_engine)
    seeded_engine.transition("claim_assessment", "ca1", "issued", "boss")
    approved = services_returns.approve_rma(seeded_engine, "rma1", "ca1", "boss")
    assert approved["state"] == "approved"
    assert seeded_engine.show("warranty", "w1", "boss")["state"] == "claim_open"
    shipment = services_returns.ship_rma(
        seeded_engine,
        "rma1",
        "ship1",
        "FastFreight",
        "FF-100",
        "2027-04-05",
        "2027-04-09",
        4500,
        "boss",
    )
    assert shipment["freight_cents"] == 4500
    assert seeded_engine.show("rma", "rma1", "boss")["state"] == "shipped"
    seeded_engine.transition("rma", "rma1", "replaced", "boss")
    settled = services_returns.settle_assessment(seeded_engine, "ca1", "boss")
    assert settled["state"] == "settled"
    assert seeded_engine.show("rma", "rma1", "boss")["state"] == "closed"
    assert seeded_engine.show("warranty", "w1", "boss")["state"] == "active"


def test_refused_assessment_cannot_approve(seeded_engine: Engine) -> None:
    _seed_rma(seeded_engine)
    make_claim_assessment(seeded_engine, decision="refused", assessed_value_cents="0.00")
    seeded_engine.transition("claim_assessment", "ca1", "issued", "boss")
    with pytest.raises(RefusalError) as caught:
        services_returns.approve_rma(seeded_engine, "rma1", "ca1", "boss")
    assert caught.value.code == "claim_refused"
    settled = services_returns.settle_assessment(seeded_engine, "ca1", "boss")
    assert settled["state"] == "settled"
    assert seeded_engine.show("rma", "rma1", "boss")["state"] == "closed"


def test_draft_assessment_refused(seeded_engine: Engine) -> None:
    _seed_rma(seeded_engine)
    make_claim_assessment(seeded_engine)
    with pytest.raises(RefusalError) as caught:
        services_returns.approve_rma(seeded_engine, "rma1", "ca1", "boss")
    assert caught.value.code == "assessment_not_issued"


def test_ship_requires_approval(seeded_engine: Engine) -> None:
    _seed_rma(seeded_engine)
    with pytest.raises(RefusalError) as caught:
        services_returns.ship_rma(
            seeded_engine,
            "rma1",
            "ship1",
            "FastFreight",
            "FF-100",
            "2027-04-05",
            "2027-04-09",
            4500,
            "boss",
        )
    assert caught.value.code == "rma_not_approved"


def test_settle_before_replacement_refused(seeded_engine: Engine) -> None:
    _seed_rma(seeded_engine)
    make_claim_assessment(seeded_engine)
    seeded_engine.transition("claim_assessment", "ca1", "issued", "boss")
    services_returns.approve_rma(seeded_engine, "rma1", "ca1", "boss")
    with pytest.raises(RefusalError) as caught:
        services_returns.settle_assessment(seeded_engine, "ca1", "boss")
    assert caught.value.code == "replacement_not_landed"


def test_returns_cli_commands(run_cli: RunCli) -> None:
    assert run_cli("init")[0] == 0
    assert (
        run_cli(
            "staff",
            "create",
            "boss",
            "--full-name",
            "Boss",
            "--role",
            "admin",
            "--email",
            "boss@example.com",
        )[0]
        == 0
    )
    code, _, err = run_cli("approve-rma", "ghost", "ca1")
    assert code == 1
    assert "not_found" in err
