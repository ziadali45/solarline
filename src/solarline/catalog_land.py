"""Land rights: leases, easements, rent reviews and bonds.

A ground-mounted array sits on somebody else's field for decades,
so the lease, the access and cable easements over neighbouring
parcels, the periodic rent review and the reinstatement bond that
guarantees the land is handed back clean are operational records,
not filing-cabinet trivia.  Rent is stated in cents per year and
indexation in basis points; nothing here estimates a market rent.
"""

from __future__ import annotations

from solarline import declarations

LAND_LEASE = declarations.seated(
    "commercial",
    name="land_lease",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.text("landlord"),
        declarations.text("parcel_ref"),
        declarations.cents("annual_rent_cents", minimum=0),
        declarations.bp("indexation_bp"),
        declarations.day("starts_on"),
        declarations.day("ends_on"),
        declarations.day("break_on", required=False),
    ),
    states=("draft", "active", "break_served", "expired", "terminated"),
    transitions={
        "draft": ("active", "terminated"),
        "active": ("break_served", "expired", "terminated"),
        "break_served": ("expired", "terminated"),
        "expired": (),
        "terminated": (),
    },
    readonly_fields=("site_id", "parcel_ref", "starts_on"),
    summary_fields=("site_id", "landlord", "parcel_ref", "ends_on"),
)

EASEMENT = declarations.seated(
    "commercial",
    name="easement",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.text("beneficiary"),
        declarations.enum("kind", ("access", "cable", "drainage", "oversail")),
        declarations.integer("width_mm", minimum=0),
        declarations.day("granted_on"),
        declarations.day("expires_on", required=False),
    ),
    states=("proposed", "granted", "registered", "lapsed"),
    transitions={
        "proposed": ("granted", "lapsed"),
        "granted": ("registered", "lapsed"),
        "registered": ("lapsed",),
        "lapsed": (),
    },
    readonly_fields=("site_id", "kind", "granted_on"),
    summary_fields=("site_id", "beneficiary", "kind"),
)

RENT_REVIEW = declarations.seated(
    "finance",
    name="rent_review",
    fields=(
        declarations.ref("lease_id", "land_lease"),
        declarations.day("review_on"),
        declarations.cents("current_rent_cents", minimum=0),
        declarations.cents("proposed_rent_cents", minimum=0),
        declarations.cents("agreed_rent_cents", required=False, minimum=0),
    ),
    states=("scheduled", "proposed", "agreed", "applied", "rejected"),
    transitions={
        "scheduled": ("proposed", "rejected"),
        "proposed": ("agreed", "rejected"),
        "agreed": ("applied",),
        "applied": (),
        "rejected": (),
    },
    readonly_fields=("lease_id", "review_on", "current_rent_cents"),
    summary_fields=("lease_id", "review_on", "proposed_rent_cents"),
)

REINSTATEMENT_BOND = declarations.seated(
    "finance",
    name="reinstatement_bond",
    fields=(
        declarations.ref("site_id", "site"),
        declarations.text("provider"),
        declarations.cents("amount_cents", minimum=0),
        declarations.day("issued_on"),
        declarations.day("expires_on"),
    ),
    states=("arranged", "active", "called", "released", "expired"),
    transitions={
        "arranged": ("active", "expired"),
        "active": ("called", "released", "expired"),
        "called": (),
        "released": (),
        "expired": (),
    },
    readonly_fields=("site_id", "provider", "issued_on"),
    summary_fields=("site_id", "provider", "amount_cents", "expires_on"),
)

ENTITIES = (LAND_LEASE, EASEMENT, RENT_REVIEW, REINSTATEMENT_BOND)
