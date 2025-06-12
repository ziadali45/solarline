"""Grid flexibility: curtailment, offers, balancing, export limits.

The network operator can instruct export down, buy flexibility
up, and cap export at the connection.  Instructions state the cap
and window, offers state price per megawatt-hour, and every
balancing action records what was actually delivered.
"""

from __future__ import annotations

from solarline import declarations

CURTAILMENT_INSTRUCTION = declarations.seated(
    "ops",
    name="curtailment_instruction",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.text("instruction_ref"),
        declarations.day("starts_on"),
        declarations.day("ends_on"),
        declarations.integer("export_cap_w", minimum=0),
        declarations.enum("reason", ("network_constraint", "negative_price", "maintenance")),
    ),
    states=("received", "acknowledged", "complied", "breached"),
    transitions={
        "received": ("acknowledged",),
        "acknowledged": ("complied", "breached"),
        "complied": (),
        "breached": (),
    },
    readonly_fields=("site_id", "instruction_ref"),
    summary_fields=("site_id", "instruction_ref", "export_cap_w", "ends_on"),
)

FLEXIBILITY_OFFER = declarations.seated(
    "commercial",
    name="flexibility_offer",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.text("market"),
        declarations.day("delivery_on"),
        declarations.integer("capacity_w", minimum=0),
        declarations.cents("price_cents_per_mwh"),
        declarations.integer("duration_minutes", minimum=0),
    ),
    states=("draft", "submitted", "accepted", "rejected", "delivered"),
    transitions={
        "draft": ("submitted",),
        "submitted": ("accepted", "rejected"),
        "accepted": ("delivered",),
        "rejected": (),
        "delivered": (),
    },
    readonly_fields=("site_id", "market", "delivery_on"),
    summary_fields=("site_id", "market", "capacity_w", "price_cents_per_mwh"),
)

BALANCING_ACTION = declarations.seated(
    "ops",
    name="balancing_action",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.day("action_on"),
        declarations.enum("direction", ("turn_up", "turn_down")),
        declarations.integer("instructed_wh", minimum=0),
        declarations.integer("delivered_wh", minimum=0),
        declarations.cents("settlement_cents"),
    ),
    states=("instructed", "delivered", "settled", "failed"),
    transitions={
        "instructed": ("delivered", "failed"),
        "delivered": ("settled",),
        "settled": (),
        "failed": (),
    },
    readonly_fields=("site_id", "action_on", "direction"),
    summary_fields=("site_id", "action_on", "direction", "delivered_wh"),
)

EXPORT_LIMIT = declarations.seated(
    "engineering",
    name="export_limit",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.integer("limit_w", minimum=0),
        declarations.day("effective_from"),
        declarations.day("effective_until"),
        declarations.text("agreement_ref"),
    ),
    states=("proposed", "active", "expired", "superseded"),
    transitions={
        "proposed": ("active",),
        "active": ("expired", "superseded"),
        "expired": (),
        "superseded": (),
    },
    readonly_fields=("site_id", "agreement_ref"),
    summary_fields=("site_id", "limit_w", "effective_from", "effective_until"),
)

ANCILLARY_CONTRACT = declarations.seated(
    "commercial",
    name="ancillary_contract",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.enum("service", ("frequency_response", "reserve", "voltage_support")),
        declarations.integer("capacity_w", minimum=0),
        declarations.cents("availability_cents_per_mw_month"),
        declarations.day("starts_on"),
        declarations.day("ends_on"),
    ),
    states=("draft", "active", "expired", "terminated"),
    transitions={
        "draft": ("active",),
        "active": ("expired", "terminated"),
        "expired": (),
        "terminated": (),
    },
    readonly_fields=("site_id", "service"),
    summary_fields=("site_id", "service", "capacity_w", "ends_on"),
)

ENTITIES = (
    CURTAILMENT_INSTRUCTION,
    FLEXIBILITY_OFFER,
    BALANCING_ACTION,
    EXPORT_LIMIT,
    ANCILLARY_CONTRACT,
)
