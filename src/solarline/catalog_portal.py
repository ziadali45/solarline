"""Customer portal: access grants and generated exports.

Portal access is a record, not a login: it states which customer
contact may see which site data and until when.  Exports are
generated artefacts with a row count and checksum reference so a
customer download can be reproduced and audited later.
"""

from __future__ import annotations

from solarline import declarations

PORTAL_ACCESS = declarations.Entity(
    name="portal_access",
    fields=(
        declarations.ref("customer_id", "customer"),
        declarations.text("contact_email"),
        declarations.enum("scope", ("site_view", "billing", "full")),
        declarations.day("granted_on"),
        declarations.day("expires_on"),
        declarations.boolean("mfa_enrolled"),
    ),
    states=("invited", "active", "suspended", "revoked", "expired"),
    transitions={
        "invited": ("active", "revoked"),
        "active": ("suspended", "revoked", "expired"),
        "suspended": ("active", "revoked", "expired"),
        "revoked": (),
        "expired": (),
    },
    readonly_fields=("customer_id", "contact_email"),
    summary_fields=("customer_id", "contact_email", "scope", "expires_on"),
)

PORTAL_EXPORT = declarations.Entity(
    name="portal_export",
    fields=(
        declarations.ref("customer_id", "customer"),
        declarations.ref("site_id", "site", required=False),
        declarations.enum("kind", ("generation", "billing", "maintenance", "documents")),
        declarations.day("period_start"),
        declarations.day("period_end"),
        declarations.integer("row_count", minimum=0),
        declarations.text("checksum"),
        declarations.day("generated_on"),
    ),
    states=("queued", "generated", "downloaded", "expired", "failed"),
    transitions={
        "queued": ("generated", "failed"),
        "generated": ("downloaded", "expired"),
        "downloaded": ("expired",),
        "expired": (),
        "failed": ("queued",),
    },
    readonly_fields=("customer_id", "kind"),
    summary_fields=("customer_id", "kind", "row_count", "generated_on"),
)

ENTITIES = (PORTAL_ACCESS, PORTAL_EXPORT)
