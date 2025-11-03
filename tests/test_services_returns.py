"""Returns workflow: assessment gates approval, shipment, settlement."""

from solarline import services_returns
from solarline.engine import Engine
from tests.conftest import (
    RunCli,
    assert_refusal,
    cli_staff,
    make_claim_assessment,
    seed_warranty_rma,
)


def _seed_rma(engine: Engine) -> None:
    seed_warranty_rma(engine)


def _ship(engine: Engine) -> dict[str, object]:
    """The standard FastFreight shipment both ship cases attempt."""
    return services_returns.ship_rma(
        engine, "rma1", "ship1", "FastFreight", "FF-100", "2027-04-05", "2027-04-09", 4500, "boss"
    )


def test_approve_ship_settle_round_trip(seeded_engine: Engine) -> None:
    _seed_rma(seeded_engine)
    make_claim_assessment(seeded_engine)
    seeded_engine.transition("claim_assessment", "ca1", "issued", "boss")
    approved = services_returns.approve_rma(seeded_engine, "rma1", "ca1", "boss")
    assert approved["state"] == "approved"
    assert seeded_engine.show("warranty", "w1", "boss")["state"] == "claim_open"
    shipment = _ship(seeded_engine)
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
    with assert_refusal("claim_refused"):
        services_returns.approve_rma(seeded_engine, "rma1", "ca1", "boss")
    settled = services_returns.settle_assessment(seeded_engine, "ca1", "boss")
    assert settled["state"] == "settled"
    assert seeded_engine.show("rma", "rma1", "boss")["state"] == "closed"


def test_draft_assessment_refused(seeded_engine: Engine) -> None:
    _seed_rma(seeded_engine)
    make_claim_assessment(seeded_engine)
    with assert_refusal("assessment_not_issued"):
        services_returns.approve_rma(seeded_engine, "rma1", "ca1", "boss")


def test_ship_requires_approval(seeded_engine: Engine) -> None:
    _seed_rma(seeded_engine)
    with assert_refusal("rma_not_approved"):
        _ship(seeded_engine)


def test_settle_before_replacement_refused(seeded_engine: Engine) -> None:
    _seed_rma(seeded_engine)
    make_claim_assessment(seeded_engine)
    seeded_engine.transition("claim_assessment", "ca1", "issued", "boss")
    services_returns.approve_rma(seeded_engine, "rma1", "ca1", "boss")
    with assert_refusal("replacement_not_landed"):
        services_returns.settle_assessment(seeded_engine, "ca1", "boss")


def test_returns_cli_commands(run_cli: RunCli) -> None:
    assert run_cli("init")[0] == 0
    cli_staff(run_cli, "boss", "Boss", "admin")
    code, _, err = run_cli("approve-rma", "ghost", "ca1")
    assert code == 1
    assert "not_found" in err
