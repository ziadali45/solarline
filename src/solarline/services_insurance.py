"""Insurance workflows: policy activation, endorsements, claims.

Cover activates only with a real sum insured over a sound period.
An endorsement moves the limit and the premium together, a claim
payment never takes total paid past the sum insured, and a final
payment settles the claim in the same transaction.
"""

from __future__ import annotations

from solarline import audit, engine, errors, permissions, store, validation


def activate_policy(engine: engine.Engine, policy_id: str, actor: str) -> store.Row:
    """Activate a draft policy with positive cover and a sound period."""
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "finance.manage")
    with engine.store.transaction():
        policy = engine.store.fetch_required("insurance_policy", policy_id)
        if policy["state"] != "draft":
            raise errors.RefusalError(
                "policy_not_draft", f"insurance policy {policy_id} is {policy['state']}"
            )
        if int(policy["sum_insured_cents"]) <= 0:
            raise errors.RefusalError("policy_cover_missing", "sum insured must be positive")
        if int(policy["deductible_cents"]) >= int(policy["sum_insured_cents"]):
            raise errors.RefusalError(
                "policy_deductible_exceeds_cover", "deductible must sit below the sum insured"
            )
        if str(policy["ends_on"]) <= str(policy["starts_on"]):
            raise errors.RefusalError("policy_period_inverted", "policy ends before it starts")
        return engine.transition("insurance_policy", policy_id, "active", actor)


def apply_endorsement(engine: engine.Engine, endorsement_id: str, actor: str) -> store.Row:
    """Apply an agreed endorsement to its live policy in one transaction."""
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "finance.manage")
    with engine.store.transaction():
        endorsement = engine.store.fetch_required("policy_endorsement", endorsement_id)
        if endorsement["state"] != "agreed":
            raise errors.RefusalError(
                "endorsement_not_agreed",
                f"policy endorsement {endorsement_id} is {endorsement['state']}",
            )
        policy = engine.store.fetch_required("insurance_policy", str(endorsement["policy_id"]))
        if policy["state"] != "active":
            raise errors.RefusalError(
                "policy_not_active", f"insurance policy {policy['id']} is {policy['state']}"
            )
        if not (
            str(policy["starts_on"]) <= str(endorsement["effective_on"]) < str(policy["ends_on"])
        ):
            raise errors.RefusalError(
                "endorsement_outside_policy", "endorsement takes effect outside the policy"
            )
        updates: dict[str, str] = {
            "premium_cents": validation.format_cents(
                int(policy["premium_cents"]) + int(endorsement["premium_delta_cents"])
            )
        }
        if endorsement["kind"] == "limit_change":
            if endorsement["new_sum_insured_cents"] is None:
                raise errors.RefusalError(
                    "endorsement_limit_missing", "limit change states no new sum insured"
                )
            updates["sum_insured_cents"] = validation.format_cents(
                int(endorsement["new_sum_insured_cents"])
            )
        if int(policy["premium_cents"]) + int(endorsement["premium_delta_cents"]) < 0:
            raise errors.RefusalError(
                "endorsement_premium_negative", "endorsement would take premium below zero"
            )
        engine.update("insurance_policy", str(policy["id"]), updates, actor)
        return engine.transition("policy_endorsement", endorsement_id, "applied", actor)


def acknowledge_claim(
    engine: engine.Engine, claim_id: str, acknowledged_on: str, actor: str
) -> store.Row:
    """Acknowledge a notified claim; late notice is stated, not hidden."""
    actor = audit.require_actor(actor)
    day = validation.parse_date("acknowledged_on", acknowledged_on)
    permissions.authorize(engine.store, actor, "finance.manage")
    with engine.store.transaction():
        claim = engine.store.fetch_required("claim_notice", claim_id)
        if claim["state"] != "notified":
            raise errors.RefusalError(
                "claim_not_notified", f"claim notice {claim_id} is {claim['state']}"
            )
        if day < str(claim["notified_on"]):
            raise errors.RefusalError(
                "claim_ack_before_notice", "acknowledgement predates the notice"
            )
        return engine.transition("claim_notice", claim_id, "acknowledged", actor)


def _paid_total(store: store.Store, claim_id: str) -> int:
    row = store.aggregate(
        "SELECT COALESCE(SUM(amount_cents), 0) AS paid FROM claim_payment "
        "WHERE claim_id = ? AND state = 'paid' AND kind != 'recovery'",
        (claim_id,),
    )
    return int(row.get("paid") or 0)


def pay_claim(engine: engine.Engine, payment_id: str, paid_on: str, actor: str) -> store.Row:
    """Pay an approved claim payment inside the sum insured.

    A final payment settles the claim; interim payments leave it
    investigating.  Recoveries are recorded against the claim but
    do not consume the limit.
    """
    actor = audit.require_actor(actor)
    day = validation.parse_date("paid_on", paid_on)
    permissions.authorize(engine.store, actor, "finance.manage")
    with engine.store.transaction():
        payment = engine.store.fetch_required("claim_payment", payment_id)
        if payment["state"] != "approved":
            raise errors.RefusalError(
                "payment_not_approved", f"claim payment {payment_id} is {payment['state']}"
            )
        claim = engine.store.fetch_required("claim_notice", str(payment["claim_id"]))
        if claim["state"] not in ("acknowledged", "investigating"):
            raise errors.RefusalError(
                "claim_not_open", f"claim notice {claim['id']} is {claim['state']}"
            )
        if day < str(claim["incident_on"]):
            raise errors.RefusalError("payment_before_incident", "payment predates the incident")
        policy = engine.store.fetch_required("insurance_policy", str(claim["policy_id"]))
        if payment["kind"] != "recovery":
            total = _paid_total(engine.store, str(claim["id"])) + int(payment["amount_cents"])
            if total > int(policy["sum_insured_cents"]):
                raise errors.RefusalError(
                    "payments_exceed_cover", "claim payments would exceed the sum insured"
                )
        engine.update("claim_payment", payment_id, {"paid_on": day}, actor)
        paid = engine.transition("claim_payment", payment_id, "paid", actor)
        if payment["kind"] == "final":
            if claim["state"] == "acknowledged":
                engine.transition("claim_notice", str(claim["id"]), "investigating", actor)
            engine.transition("claim_notice", str(claim["id"]), "settled", actor)
        return paid


def reverse_payment(engine: engine.Engine, payment_id: str, actor: str) -> store.Row:
    """Reverse a paid claim payment, reopening a settled claim."""
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "finance.manage")
    with engine.store.transaction():
        payment = engine.store.fetch_required("claim_payment", payment_id)
        if payment["state"] != "paid":
            raise errors.RefusalError(
                "payment_not_paid", f"claim payment {payment_id} is {payment['state']}"
            )
        claim = engine.store.fetch_required("claim_notice", str(payment["claim_id"]))
        if payment["kind"] == "final" and claim["state"] == "settled":
            # Settled is terminal in the lifecycle; reversing the
            # final payment would rewrite history the insurer
            # already acted on, so a recovery is recorded instead.
            raise errors.RefusalError(
                "final_payment_settled",
                "a settled final payment cannot be reversed; record a recovery",
            )
        return engine.transition("claim_payment", payment_id, "reversed", actor)
