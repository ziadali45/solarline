"""Warranties and returns: manufacturer promises tracked to expiry."""

from __future__ import annotations

from solarline import declarations

WARRANTY = declarations.Entity(
    name="warranty",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.enum("component", ("panel", "inverter", "battery", "mounting", "workmanship")),
        declarations.text("manufacturer"),
        declarations.text("serial_number", required=False),
        declarations.day("starts_on"),
        declarations.day("expires_on"),
        declarations.cents("cover_limit_cents", minimum=0),
    ),
    states=("active", "claim_open", "expired", "void"),
    transitions={
        "active": ("claim_open", "expired", "void"),
        "claim_open": ("active", "expired", "void"),
        "expired": (),
        "void": (),
    },
    readonly_fields=("site_id",),
    summary_fields=("site_id", "component", "expires_on"),
)

RMA = declarations.Entity(
    name="rma",
    fields=(
        declarations.ref("warranty_id", "warranty"),
        declarations.text("fault_summary"),
        declarations.day("raised_on"),
        declarations.text("manufacturer_reference", required=False),
        declarations.cents("claim_value_cents", minimum=0),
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
    readonly_fields=("warranty_id",),
    summary_fields=("warranty_id", "raised_on", "claim_value_cents"),
)


ENTITIES = (
    WARRANTY,
    RMA,
)
