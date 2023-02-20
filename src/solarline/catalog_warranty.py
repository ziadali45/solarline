"""Warranties and returns: manufacturer promises tracked to expiry."""

from __future__ import annotations

from solarline.declarations import Entity, cents, day, enum, ref, text
from solarline.engine import Catalog

WARRANTY = Entity(
    name="warranty",
    fields=(
        ref("site_id", "site"),
        enum("component", ("panel", "inverter", "battery", "mounting", "workmanship")),
        text("manufacturer"),
        text("serial_number", required=False),
        day("starts_on"),
        day("expires_on"),
        cents("cover_limit_cents", minimum=0),
    ),
    states=("active", "claim_open", "expired", "void"),
    transitions={
        "active": ("claim_open", "expired", "void"),
        "claim_open": ("active", "expired", "void"),
        "expired": (),
        "void": (),
    },
    create_permission="ops.write",
    update_permission="ops.write",
    manage_permission="ops.manage",
    readonly_fields=("site_id",),
    summary_fields=("site_id", "component", "expires_on"),
)

RMA = Entity(
    name="rma",
    fields=(
        ref("warranty_id", "warranty"),
        text("fault_summary"),
        day("raised_on"),
        text("manufacturer_reference", required=False),
        cents("claim_value_cents", minimum=0),
    ),
    states=("raised", "approved", "shipped", "replaced", "rejected", "closed"),
    transitions={
        "raised": ("approved", "rejected"),
        "approved": ("shipped",),
        "shipped": ("replaced",),
        "replaced": ("closed",),
        "rejected": ("closed",),
        "closed": (),
    },
    create_permission="ops.write",
    update_permission="ops.write",
    manage_permission="ops.manage",
    readonly_fields=("warranty_id",),
    summary_fields=("warranty_id", "raised_on", "claim_value_cents"),
)


def register(catalog: Catalog) -> None:
    catalog.register(WARRANTY)
    catalog.register(RMA)
