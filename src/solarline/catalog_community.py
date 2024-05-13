"""Community energy: shared generation, members, allocation, bills.

An energy community owns generation its members share by stated
allocation, never by informal promise.  An allocation period states
what was generated and what was allocated in the same record, so an
over-allocation is visible in the book rather than discovered by a
member.  Member bills price allocated energy at the period price.
"""

from __future__ import annotations

from solarline.declarations import bp, cents, day, enum, integer, ref, seated, text

ENERGY_COMMUNITY = seated(
    "commercial",
    name="energy_community",
    fields=(
        text("name"),
        text("region"),
        enum("legal_form", ("cooperative", "company", "association")),
        integer("capacity_w", minimum=0),
        cents("share_price_cents", minimum=0),
        day("founded_on"),
    ),
    states=("forming", "active", "suspended", "dissolved"),
    transitions={
        "forming": ("active", "dissolved"),
        "active": ("suspended", "dissolved"),
        "suspended": ("active", "dissolved"),
        "dissolved": (),
    },
    readonly_fields=("founded_on", "legal_form"),
    summary_fields=("name", "region", "capacity_w"),
)

COMMUNITY_MEMBER = seated(
    "commercial",
    name="community_member",
    fields=(
        ref("community_id", "energy_community"),
        ref("customer_id", "customer"),
        integer("shares", minimum=0),
        bp("allocation_bp"),
        day("joined_on"),
        day("exited_on", required=False),
    ),
    states=("applicant", "active", "suspended", "exited"),
    transitions={
        "applicant": ("active", "exited"),
        "active": ("suspended", "exited"),
        "suspended": ("active", "exited"),
        "exited": (),
    },
    readonly_fields=("community_id", "customer_id", "joined_on"),
    summary_fields=("community_id", "customer_id", "shares", "allocation_bp"),
)

ALLOCATION_PERIOD = seated(
    "commercial",
    name="allocation_period",
    fields=(
        ref("community_id", "energy_community"),
        day("period_start"),
        day("period_end"),
        integer("generated_wh", minimum=0),
        integer("allocated_wh", minimum=0),
        cents("price_cents_per_kwh", minimum=0),
    ),
    states=("draft", "allocated", "settled", "cancelled"),
    transitions={
        "draft": ("allocated", "cancelled"),
        "allocated": ("settled", "cancelled"),
        "settled": (),
        "cancelled": (),
    },
    readonly_fields=("community_id", "period_start", "period_end"),
    summary_fields=("community_id", "generated_wh", "allocated_wh"),
)

MEMBER_BILL = seated(
    "finance",
    name="member_bill",
    fields=(
        ref("member_id", "community_member"),
        ref("period_id", "allocation_period"),
        integer("energy_wh", minimum=0),
        cents("amount_cents", minimum=0),
        day("issued_on"),
        day("due_on"),
        day("paid_on", required=False),
    ),
    states=("issued", "paid", "overdue", "written_off"),
    transitions={
        "issued": ("paid", "overdue", "written_off"),
        "overdue": ("paid", "written_off"),
        "paid": (),
        "written_off": (),
    },
    readonly_fields=("member_id", "period_id", "energy_wh", "amount_cents"),
    summary_fields=("member_id", "energy_wh", "amount_cents", "due_on"),
)

ENTITIES = (ENERGY_COMMUNITY, COMMUNITY_MEMBER, ALLOCATION_PERIOD, MEMBER_BILL)
