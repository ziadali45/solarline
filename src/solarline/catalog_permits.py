"""Permits and grid connection: permission to build and to export."""

from __future__ import annotations

from solarline.declarations import Entity, cents, day, enum, integer, ref, text
from solarline.engine import Catalog

PERMIT = Entity(
    name="permit",
    fields=(
        ref("site_id", "site"),
        enum("kind", ("building", "electrical", "structural", "heritage", "environmental")),
        text("authority"),
        text("reference", required=False),
        day("submitted_on", required=False),
        day("expires_on", required=False),
        cents("fee_cents", minimum=0),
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
    create_permission="ops.write",
    update_permission="ops.write",
    manage_permission="ops.manage",
    readonly_fields=("site_id",),
    summary_fields=("site_id", "kind", "authority"),
)

GRID_CONNECTION = Entity(
    name="grid_connection",
    fields=(
        ref("site_id", "site"),
        text("network_operator"),
        integer("export_limit_w", minimum=0),
        enum("connection_type", ("single_phase", "three_phase", "hv")),
        text("meter_point_id", required=False, unique=True),
        day("energised_on", required=False),
        cents("connection_fee_cents", minimum=0),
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
    create_permission="engineering.write",
    update_permission="engineering.write",
    manage_permission="engineering.manage",
    readonly_fields=("site_id",),
    summary_fields=("site_id", "network_operator", "export_limit_w"),
)


def register(catalog: Catalog) -> None:
    catalog.register(PERMIT)
    catalog.register(GRID_CONNECTION)
