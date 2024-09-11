"""CRM pipeline: leads, opportunities, sales activities, campaigns.

A lead is an enquiry before it is a customer; an opportunity is a
priced chance with a stated probability, never a forecast dressed
as revenue.  Activities are the dated next actions that keep the
pipeline honest, and campaigns carry the budget their leads cost.
"""

from __future__ import annotations

from solarline import declarations

LEAD = declarations.seated(
    "commercial",
    name="lead",
    fields=(
        declarations.ref("customer_id", "customer", required=False),
        declarations.text("contact_name"),
        declarations.text("email"),
        declarations.enum("source", ("referral", "web", "campaign", "partner", "walk_in")),
        declarations.integer("estimated_capacity_w", minimum=0),
        declarations.bp("score_bp"),
        declarations.ref("owner_id", "staff"),
        declarations.day("received_on"),
        declarations.day("next_action_on", required=False),
    ),
    states=("new", "qualified", "nurture", "converted", "disqualified"),
    transitions={
        "new": ("qualified", "nurture", "disqualified"),
        "qualified": ("converted", "nurture", "disqualified"),
        "nurture": ("qualified", "disqualified"),
        "converted": (),
        "disqualified": (),
    },
    readonly_fields=("email", "received_on"),
    summary_fields=("contact_name", "source", "score_bp", "owner_id"),
)

OPPORTUNITY = declarations.seated(
    "commercial",
    name="opportunity",
    fields=(
        declarations.ref("lead_id", "lead"),
        declarations.ref("customer_id", "customer"),
        declarations.ref("owner_id", "staff"),
        declarations.cents("value_cents", minimum=0),
        declarations.bp("probability_bp"),
        declarations.integer("capacity_w", minimum=0),
        declarations.day("expected_close_on"),
    ),
    states=("open", "proposal", "negotiation", "won", "lost"),
    transitions={
        "open": ("proposal", "lost"),
        "proposal": ("negotiation", "lost"),
        "negotiation": ("won", "lost"),
        "won": (),
        "lost": (),
    },
    readonly_fields=("lead_id", "customer_id"),
    summary_fields=("customer_id", "value_cents", "probability_bp", "expected_close_on"),
)

SALES_ACTIVITY = declarations.seated(
    "commercial",
    name="sales_activity",
    fields=(
        declarations.ref("opportunity_id", "opportunity", required=False),
        declarations.ref("lead_id", "lead", required=False),
        declarations.ref("owner_id", "staff"),
        declarations.enum("kind", ("call", "email", "meeting", "site_visit")),
        declarations.day("due_on"),
        declarations.day("completed_on", required=False),
        declarations.text("outcome", required=False),
    ),
    states=("planned", "done", "cancelled"),
    transitions={
        "planned": ("done", "cancelled"),
        "done": (),
        "cancelled": (),
    },
    summary_fields=("kind", "due_on", "owner_id"),
)

CAMPAIGN = declarations.seated(
    "commercial",
    name="campaign",
    fields=(
        declarations.text("name"),
        declarations.enum("channel", ("search", "social", "referral", "event", "partner")),
        declarations.cents("budget_cents", minimum=0),
        declarations.cents("spent_cents", minimum=0),
        declarations.integer("target_leads", minimum=0),
        declarations.day("starts_on"),
        declarations.day("ends_on"),
    ),
    states=("draft", "running", "paused", "completed", "cancelled"),
    transitions={
        "draft": ("running", "cancelled"),
        "running": ("paused", "completed", "cancelled"),
        "paused": ("running", "completed", "cancelled"),
        "completed": (),
        "cancelled": (),
    },
    readonly_fields=("starts_on",),
    summary_fields=("name", "channel", "budget_cents", "ends_on"),
)

ENTITIES = (LEAD, OPPORTUNITY, SALES_ACTIVITY, CAMPAIGN)
