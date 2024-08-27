"""Returns workflows: assessment, approval, shipment and settlement.

Each operation moves the RMA, its warranty and its assessment
together in one transaction, re-reading inside the lock, so the
three records can never disagree about whether a claim is open.
"""

from __future__ import annotations

from solarline import audit, errors, permissions, validation
from solarline.engine import Engine
from solarline.store import Row


def _fetch(engine: Engine, entity: str, record_id: str) -> Row:
    row = engine.store.fetch(entity, record_id)
    if row is None:
        raise errors.not_found(entity, record_id)
    return row


def approve_rma(engine: Engine, rma_id: str, assessment_id: str, actor: str) -> Row:
    """Approve a raised RMA against an issued covered assessment.

    The warranty moves to claim_open in the same transaction; a
    refused assessment, a mismatched warranty or an assessment that
    was never issued refuses the approval outright.
    """
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "ops.manage")
    with engine.store.transaction():
        rma = _fetch(engine, "rma", rma_id)
        if rma["state"] != "raised":
            raise errors.RefusalError("rma_not_raised", f"rma {rma_id} is {rma['state']}")
        assessment = _fetch(engine, "claim_assessment", assessment_id)
        if assessment["state"] != "issued":
            raise errors.RefusalError(
                "assessment_not_issued",
                f"assessment {assessment_id} is {assessment['state']}",
            )
        if assessment["decision"] == "refused":
            raise errors.RefusalError("claim_refused", "a refused assessment cannot approve an RMA")
        if str(assessment["warranty_id"]) != str(rma["warranty_id"]):
            raise errors.RefusalError(
                "assessment_warranty_mismatch",
                "assessment covers a different warranty than the RMA",
            )
        warranty = _fetch(engine, "warranty", str(rma["warranty_id"]))
        if warranty["state"] == "active":
            engine.transition("warranty", str(warranty["id"]), "claim_open", actor)
        elif warranty["state"] != "claim_open":
            raise errors.RefusalError("warranty_not_live", f"warranty is {warranty['state']}")
        return engine.transition("rma", rma_id, "approved", actor)


def ship_rma(
    engine: Engine,
    rma_id: str,
    shipment_id: str,
    carrier: str,
    tracking_reference: str,
    shipped_on: str,
    expected_on: str,
    freight_cents: int,
    actor: str,
) -> Row:
    """Book the outbound shipment and move the RMA to shipped atomically."""
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "ops.manage")
    with engine.store.transaction():
        rma = _fetch(engine, "rma", rma_id)
        if rma["state"] != "approved":
            raise errors.RefusalError("rma_not_approved", f"rma {rma_id} is {rma['state']}")
        shipment = engine.create(
            "rma_shipment",
            shipment_id,
            {
                "rma_id": rma_id,
                "direction": "outbound",
                "carrier": carrier,
                "tracking_reference": tracking_reference,
                "shipped_on": shipped_on,
                "expected_on": expected_on,
                "freight_cents": validation.format_cents(freight_cents),
                "units": "1",
            },
            actor,
        )
        engine.transition("rma_shipment", shipment_id, "in_transit", actor)
        engine.transition("rma", rma_id, "shipped", actor)
        return shipment


def settle_assessment(engine: Engine, assessment_id: str, actor: str) -> Row:
    """Settle an issued assessment and close its RMA when replaced.

    A covered claim settles only once the replacement landed (RMA
    replaced); a refused claim settles by closing a rejected RMA.
    The warranty returns to active when no other claim is open.
    """
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "finance.manage")
    with engine.store.transaction():
        assessment = _fetch(engine, "claim_assessment", assessment_id)
        if assessment["state"] != "issued":
            raise errors.RefusalError(
                "assessment_not_issued",
                f"assessment {assessment_id} is {assessment['state']}",
            )
        rma_id = assessment.get("rma_id")
        if rma_id:
            rma = _fetch(engine, "rma", str(rma_id))
            if assessment["decision"] == "refused":
                if rma["state"] == "raised":
                    engine.transition("rma", str(rma_id), "rejected", actor)
                    rma = _fetch(engine, "rma", str(rma_id))
                if rma["state"] != "rejected":
                    raise errors.RefusalError("rma_not_rejected", f"rma {rma_id} is {rma['state']}")
            elif rma["state"] != "replaced":
                raise errors.RefusalError(
                    "replacement_not_landed",
                    f"rma {rma_id} is {rma['state']}, not replaced",
                )
            engine.transition("rma", str(rma_id), "closed", actor)
        settled = engine.transition("claim_assessment", assessment_id, "settled", actor)
        warranty = _fetch(engine, "warranty", str(assessment["warranty_id"]))
        if warranty["state"] == "claim_open":
            open_claims = engine.store.aggregate(
                "SELECT COUNT(*) AS n FROM rma WHERE warranty_id = ? "
                "AND state NOT IN ('closed', 'rejected')",
                (str(warranty["id"]),),
            )
            if int(open_claims.get("n") or 0) == 0:
                engine.transition("warranty", str(warranty["id"]), "active", actor)
        return settled
