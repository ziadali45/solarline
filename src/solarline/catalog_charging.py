"""EV charging operations: charge points, sessions, roaming, prices.

A charge point is a physical connector at a site with a rated power;
a session records energy actually delivered and what it cost, never
an estimate.  Roaming partners state their fee in basis points, and
a charging tariff prices energy and idle time separately so a driver
blocking a bay is visible as its own line.
"""

from __future__ import annotations

from solarline.declarations import bp, cents, day, enum, integer, ref, seated, text

CHARGE_POINT = seated(
    "ops",
    name="charge_point",
    fields=(
        ref("site_id", "site"),
        text("code"),
        integer("rated_w", minimum=0),
        enum("connector", ("type2", "ccs", "chademo")),
        day("installed_on"),
    ),
    states=("planned", "active", "faulted", "retired"),
    transitions={
        "planned": ("active", "retired"),
        "active": ("faulted", "retired"),
        "faulted": ("active", "retired"),
        "retired": (),
    },
    readonly_fields=("site_id", "code", "installed_on"),
    summary_fields=("site_id", "code", "rated_w", "connector"),
)

CHARGING_SESSION = seated(
    "ops",
    name="charging_session",
    fields=(
        ref("charge_point_id", "charge_point"),
        ref("customer_id", "customer"),
        day("started_on"),
        integer("energy_wh", minimum=0),
        integer("idle_minutes", minimum=0),
        cents("amount_cents", minimum=0),
    ),
    states=("open", "completed", "billed", "cancelled"),
    transitions={
        "open": ("completed", "cancelled"),
        "completed": ("billed",),
        "billed": (),
        "cancelled": (),
    },
    readonly_fields=("charge_point_id", "customer_id", "started_on"),
    summary_fields=("charge_point_id", "customer_id", "energy_wh", "amount_cents"),
)

ROAMING_PARTNER = seated(
    "commercial",
    name="roaming_partner",
    fields=(
        text("name"),
        text("country_code"),
        bp("fee_bp"),
        day("joined_on"),
        day("ended_on", required=False),
    ),
    states=("prospect", "active", "suspended", "ended"),
    transitions={
        "prospect": ("active", "ended"),
        "active": ("suspended", "ended"),
        "suspended": ("active", "ended"),
        "ended": (),
    },
    readonly_fields=("name", "joined_on"),
    summary_fields=("name", "country_code", "fee_bp"),
)

CHARGING_TARIFF = seated(
    "commercial",
    name="charging_tariff",
    fields=(
        ref("partner_id", "roaming_partner", required=False),
        text("name"),
        cents("price_cents_per_kwh", minimum=0),
        cents("idle_fee_cents_per_hour", minimum=0),
        day("valid_from"),
        day("valid_until"),
    ),
    states=("draft", "active", "superseded", "expired"),
    transitions={
        "draft": ("active", "expired"),
        "active": ("superseded", "expired"),
        "superseded": (),
        "expired": (),
    },
    readonly_fields=("name", "valid_from"),
    summary_fields=("name", "price_cents_per_kwh", "valid_until"),
)

ENTITIES = (CHARGE_POINT, CHARGING_SESSION, ROAMING_PARTNER, CHARGING_TARIFF)
