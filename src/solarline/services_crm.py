"""CRM workflows: qualification, conversion, activities and spend.

Each operation moves the lead, opportunity, customer and campaign
records together in one transaction, re-reading inside the lock.
A lead converts only once, campaign spend never exceeds the stated
budget silently, and a won opportunity activates its customer in
the same boundary.
"""

from __future__ import annotations

from solarline import audit, engine, errors, permissions, store, validation


def qualify_lead(
    engine: engine.Engine, lead_id: str, minimum_score_bp: int, actor: str
) -> store.Row:
    """Qualify a lead whose score meets the stated threshold.

    A lead below the threshold is refused with its score, never
    quietly nurtured under a qualified name.
    """
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "commercial.manage")
    validation.require_bp("minimum_score_bp", minimum_score_bp)
    with engine.store.transaction():
        lead = engine.store.fetch_required("lead", lead_id)
        if lead["state"] not in ("new", "nurture"):
            raise errors.RefusalError("lead_not_qualifiable", f"lead {lead_id} is {lead['state']}")
        if int(lead["score_bp"]) < minimum_score_bp:
            raise errors.RefusalError(
                "lead_score_too_low",
                f"lead score {lead['score_bp']} bp is below {minimum_score_bp} bp",
            )
        return engine.transition("lead", lead_id, "qualified", actor)


def convert_lead(
    engine: engine.Engine,
    lead_id: str,
    customer_id: str,
    opportunity_id: str,
    value_cents: int,
    probability_bp: int,
    expected_close_on: str,
    actor: str,
) -> store.Row:
    """Convert a qualified lead into a customer opportunity atomically.

    The customer is created as a prospect when it does not exist
    yet, reusing the lead contact details; an existing customer is
    linked, never duplicated.  The lead ends converted and frozen.
    """
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "commercial.manage")
    validation.require_non_negative("value_cents", value_cents)
    validation.require_bp("probability_bp", probability_bp)
    close_on = validation.parse_date("expected_close_on", expected_close_on)
    with engine.store.transaction():
        lead = engine.store.fetch_required("lead", lead_id)
        if lead["state"] != "qualified":
            raise errors.RefusalError("lead_not_qualified", f"lead {lead_id} is {lead['state']}")
        linked = lead["customer_id"]
        if linked is not None and str(linked) != customer_id:
            raise errors.RefusalError(
                "lead_customer_mismatch",
                f"lead is linked to customer {linked}, not {customer_id}",
            )
        if engine.store.fetch("customer", customer_id) is None:
            engine.create(
                "customer",
                customer_id,
                {
                    "name": str(lead["contact_name"]),
                    "kind": "residential",
                    "email": str(lead["email"]),
                    "credit_limit_cents": "0",
                },
                actor,
            )
        opportunity = engine.create(
            "opportunity",
            opportunity_id,
            {
                "lead_id": lead_id,
                "customer_id": customer_id,
                "owner_id": str(lead["owner_id"]),
                "value_cents": validation.format_cents(value_cents),
                "probability_bp": str(probability_bp),
                "capacity_w": str(lead["estimated_capacity_w"]),
                "expected_close_on": close_on,
            },
            actor,
        )
        engine.transition("lead", lead_id, "converted", actor)
    return opportunity


def complete_activity(
    engine: engine.Engine, activity_id: str, completed_on: str, outcome: str, actor: str
) -> store.Row:
    """Complete a planned sales activity with its outcome recorded."""
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "commercial.write")
    done_on = validation.parse_date("completed_on", completed_on)
    if not outcome.strip():
        raise errors.RefusalError("bad_value", "outcome must not be blank")
    with engine.store.transaction():
        activity = engine.store.fetch_required("sales_activity", activity_id)
        if activity["state"] != "planned":
            raise errors.RefusalError(
                "activity_not_planned", f"activity {activity_id} is {activity['state']}"
            )
        engine.update(
            "sales_activity",
            activity_id,
            {"completed_on": done_on, "outcome": outcome.strip()},
            actor,
        )
        return engine.transition("sales_activity", activity_id, "done", actor)


def win_opportunity(engine: engine.Engine, opportunity_id: str, actor: str) -> store.Row:
    """Win a negotiating opportunity and activate its customer."""
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "commercial.manage")
    with engine.store.transaction():
        opportunity = engine.store.fetch_required("opportunity", opportunity_id)
        if opportunity["state"] != "negotiation":
            raise errors.RefusalError(
                "opportunity_not_negotiating",
                f"opportunity {opportunity_id} is {opportunity['state']}",
            )
        customer = engine.store.fetch_required("customer", str(opportunity["customer_id"]))
        if customer["state"] == "prospect":
            engine.transition("customer", str(customer["id"]), "active", actor)
        elif customer["state"] == "closed":
            raise errors.RefusalError("customer_closed", "a closed customer cannot win work")
        return engine.transition("opportunity", opportunity_id, "won", actor)


def record_campaign_spend(
    engine: engine.Engine, campaign_id: str, amount_cents: int, actor: str
) -> store.Row:
    """Add spend to a running campaign, refusing past its budget."""
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, "commercial.write")
    validation.require_non_negative("amount_cents", amount_cents)
    with engine.store.transaction():
        campaign = engine.store.fetch_required("campaign", campaign_id)
        if campaign["state"] != "running":
            raise errors.RefusalError(
                "campaign_not_running", f"campaign {campaign_id} is {campaign['state']}"
            )
        spent = int(campaign["spent_cents"]) + amount_cents
        if spent > int(campaign["budget_cents"]):
            raise errors.RefusalError(
                "campaign_budget_exceeded",
                f"spend {spent} cents exceeds budget {campaign['budget_cents']} cents",
            )
        return engine.update(
            "campaign", campaign_id, {"spent_cents": validation.format_cents(spent)}, actor
        )
