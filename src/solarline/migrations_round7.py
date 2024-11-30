"""Literal migration DDL, round-seven era: entity depth areas.

New tables carry real foreign-key references where they point at an
entity.  Shipped DDL is never edited; a correction is a new
migration appended after these.
"""

from __future__ import annotations

from solarline.migrations_core import Migration, entity_table

MIGRATIONS_ROUND7: list[Migration] = [
    (
        30,
        (
            entity_table(
                "land_lease",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "landlord TEXT NOT NULL,\n        "
                "parcel_ref TEXT NOT NULL,\n        "
                "annual_rent_cents INTEGER NOT NULL,\n        "
                "indexation_bp INTEGER NOT NULL,\n        "
                "starts_on TEXT NOT NULL,\n        "
                "ends_on TEXT NOT NULL,\n        "
                "break_on TEXT,",
            ),
            entity_table(
                "easement",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "beneficiary TEXT NOT NULL,\n        "
                "kind TEXT NOT NULL,\n        "
                "width_mm INTEGER NOT NULL,\n        "
                "granted_on TEXT NOT NULL,\n        "
                "expires_on TEXT,",
            ),
            entity_table(
                "rent_review",
                "lease_id TEXT NOT NULL REFERENCES land_lease(id),\n        "
                "review_on TEXT NOT NULL,\n        "
                "current_rent_cents INTEGER NOT NULL,\n        "
                "proposed_rent_cents INTEGER NOT NULL,\n        "
                "agreed_rent_cents INTEGER,",
            ),
            entity_table(
                "reinstatement_bond",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "provider TEXT NOT NULL,\n        "
                "amount_cents INTEGER NOT NULL,\n        "
                "issued_on TEXT NOT NULL,\n        "
                "expires_on TEXT NOT NULL,",
            ),
        ),
    ),
]
