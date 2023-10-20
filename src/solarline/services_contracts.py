"""Contract workflows: renewals and SLA credits in one transaction."""

from __future__ import annotations

from solarline import audit, permissions
from solarline.engine import Engine
from solarline.errors import RefusalError, not_found
from solarline.store import Row
from solarline.validation import format_cents


def accept_renewal(engine: Engine, renewal_id: str, actor: str) -> Row:
    """Accept an offered renewal and extend its contract atomically.

    The contract end date and annual fee move to the offered terms;
    a renewal for a terminated contract is refused, never applied.
    """
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "commercial.manage")
    with engine.store.transaction():
        renewal = engine.store.fetch("contract_renewal", renewal_id)
        if renewal is None:
            raise not_found("contract_renewal", renewal_id)
        if renewal["state"] != "offered":
            raise RefusalError(
                "renewal_not_offered",
                f"renewal {renewal_id} is {renewal['state']}, not offered",
            )
        contract = engine.store.fetch("service_contract", str(renewal["contract_id"]))
        if contract is None:
            raise not_found("service_contract", str(renewal["contract_id"]))
        if contract["state"] not in ("active", "suspended"):
            raise RefusalError(
                "contract_not_live",
                f"contract {contract['id']} is {contract['state']}",
            )
        engine.transition("contract_renewal", renewal_id, "accepted", actor)
        updated = engine.update(
            "service_contract",
            str(contract["id"]),
            {
                "ends_on": str(renewal["new_ends_on"]),
                "annual_fee_cents": format_cents(int(renewal["new_annual_fee_cents"])),
            },
            actor,
        )
    return updated


def apply_sla_credit(engine: Engine, credit_id: str, actor: str) -> Row:
    """Apply an approved SLA credit, refusing a credit with no shortfall."""
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "finance.manage")
    with engine.store.transaction():
        credit = engine.store.fetch("sla_credit", credit_id)
        if credit is None:
            raise not_found("sla_credit", credit_id)
        if credit["state"] != "approved":
            raise RefusalError(
                "credit_not_approved",
                f"credit {credit_id} is {credit['state']}, not approved",
            )
        if int(credit["measured_availability_bp"]) >= int(credit["target_availability_bp"]):
            raise RefusalError(
                "credit_without_shortfall",
                "measured availability met the target; nothing to credit",
            )
        applied = engine.transition("sla_credit", credit_id, "applied", actor)
    return applied
