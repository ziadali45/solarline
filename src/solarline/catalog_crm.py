"""CRM pipeline: leads, opportunities, sales activities, campaigns.

A lead is an enquiry before it is a customer; an opportunity is a
priced chance with a stated probability, never a forecast dressed
as revenue.  Activities are the dated next actions that keep the
pipeline honest, and campaigns carry the budget their leads cost.
"""

from __future__ import annotations

from solarline.declarations import bp, cents, day, enum, integer, ref, seated, text

LEAD = seated(
    "commercial",
    name="lead",
    fields=(
        ref("customer_id", "customer", required=False),
        text("contact_name"),
        text("email"),
        enum("source", ("referral", "web", "campaign", "partner", "walk_in")),
        integer("estimated_capacity_w", minimum=0),
        bp("score_bp"),
        ref("owner_id", "staff"),
        day("received_on"),
        day("next_action_on", required=False),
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

OPPORTUNITY = seated(
    "commercial",
    name="opportunity",
    fields=(
        ref("lead_id", "lead"),
        ref("customer_id", "customer"),
        ref("owner_id", "staff"),
        cents("value_cents", minimum=0),
        bp("probability_bp"),
        integer("capacity_w", minimum=0),
        day("expected_close_on"),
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

SALES_ACTIVITY = seated(
    "commercial",
    name="sales_activity",
    fields=(
        ref("opportunity_id", "opportunity", required=False),
        ref("lead_id", "lead", required=False),
        ref("owner_id", "staff"),
        enum("kind", ("call", "email", "meeting", "site_visit")),
        day("due_on"),
        day("completed_on", required=False),
        text("outcome", required=False),
    ),
    states=("planned", "done", "cancelled"),
    transitions={
        "planned": ("done", "cancelled"),
        "done": (),
        "cancelled": (),
    },
    summary_fields=("kind", "due_on", "owner_id"),
)

CAMPAIGN = seated(
    "commercial",
    name="campaign",
    fields=(
        text("name"),
        enum("channel", ("search", "social", "referral", "event", "partner")),
        cents("budget_cents", minimum=0),
        cents("spent_cents", minimum=0),
        integer("target_leads", minimum=0),
        day("starts_on"),
        day("ends_on"),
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
