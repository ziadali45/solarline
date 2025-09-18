"""
Community engagement: Consultation, benefit funds, objections and neighbour notice keep
planning consent durable.
"""

from __future__ import annotations

from solarline import declarations

STAKEHOLDER_CONSULTATION = declarations.chain(
    "commercial",
    name="stakeholder_consultation",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.day("opened_on"),
        declarations.day("closes_on"),
        declarations.integer("responses", minimum=0),
        declarations.integer("support_bp", minimum=0),
    ),
    states=("planned", "open", "closed", "reported"),
    readonly_fields=("site_id", "opened_on"),
    summary_fields=("site_id", "opened_on", "closes_on", "responses"),
    unique_fields=("site_id", "opened_on"),
)

COMMUNITY_BENEFIT_FUND = declarations.chain(
    "commercial",
    name="community_benefit_fund",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.cents("annual_cents", minimum=0),
        declarations.cents("disbursed_cents", minimum=0),
        declarations.integer("year", minimum=0),
        declarations.text("administrator"),
    ),
    states=("established", "disbursing", "closed"),
    readonly_fields=("site_id", "annual_cents"),
    summary_fields=("site_id", "annual_cents", "disbursed_cents", "year"),
    unique_fields=("site_id", "year"),
)

PLANNING_OBJECTION = declarations.chain(
    "commercial",
    name="planning_objection",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.text("objector"),
        declarations.day("received_on"),
        declarations.enum("grounds", ("visual", "noise", "traffic", "ecology", "other")),
        declarations.day("response_due_on"),
    ),
    states=("received", "responded", "withdrawn", "upheld"),
    readonly_fields=("site_id", "objector"),
    summary_fields=("site_id", "objector", "received_on", "grounds"),
    unique_fields=("site_id", "objector", "received_on"),
)

NEIGHBOUR_NOTIFICATION = declarations.chain(
    "commercial",
    name="neighbour_notification",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.day("sent_on"),
        declarations.integer("households", minimum=0),
        declarations.integer("radius_m", minimum=0),
        declarations.text("method"),
    ),
    states=("draft", "sent", "acknowledged"),
    readonly_fields=("site_id", "sent_on"),
    summary_fields=("site_id", "sent_on", "households", "radius_m"),
    unique_fields=("site_id", "sent_on", "method"),
)

ENTITIES = (
    STAKEHOLDER_CONSULTATION,
    COMMUNITY_BENEFIT_FUND,
    PLANNING_OBJECTION,
    NEIGHBOUR_NOTIFICATION,
)
