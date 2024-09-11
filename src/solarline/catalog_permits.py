"""Permits and grid connection: permission to build and to export."""

from __future__ import annotations

from solarline import declarations

PERMIT = declarations.Entity(
    name="permit",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.enum(
            "kind", ("building", "electrical", "structural", "heritage", "environmental")
        ),
        declarations.text("authority"),
        declarations.text("reference", required=False),
        declarations.day("submitted_on", required=False),
        declarations.day("expires_on", required=False),
        declarations.cents("fee_cents", minimum=0),
    ),
    states=("draft", "submitted", "approved", "rejected", "expired", "cancelled"),
    transitions={
        "draft": ("submitted", "cancelled"),
        "submitted": ("approved", "rejected", "cancelled"),
        "approved": ("expired",),
        "rejected": ("draft", "cancelled"),
        "expired": ("draft",),
        "cancelled": (),
    },
    readonly_fields=("site_id",),
    summary_fields=("site_id", "kind", "authority"),
)

GRID_CONNECTION = declarations.seated(
    "engineering",
    name="grid_connection",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.text("network_operator"),
        declarations.integer("export_limit_w", minimum=0),
        declarations.enum("connection_type", ("single_phase", "three_phase", "hv")),
        declarations.text("meter_point_id", required=False, unique=True),
        declarations.day("energised_on", required=False),
        declarations.cents("connection_fee_cents", minimum=0),
    ),
    states=("applied", "offered", "accepted", "energised", "suspended", "cancelled"),
    transitions={
        "applied": ("offered", "cancelled"),
        "offered": ("accepted", "cancelled"),
        "accepted": ("energised", "cancelled"),
        "energised": ("suspended",),
        "suspended": ("energised",),
        "cancelled": (),
    },
    readonly_fields=("site_id",),
    summary_fields=("site_id", "network_operator", "export_limit_w"),
)


ENTITIES = (
    PERMIT,
    GRID_CONNECTION,
)
