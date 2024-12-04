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
    (
        31,
        (
            entity_table(
                "insurance_policy",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "insurer TEXT NOT NULL,\n        "
                "policy_number TEXT NOT NULL,\n        "
                "cover_kind TEXT NOT NULL,\n        "
                "sum_insured_cents INTEGER NOT NULL,\n        "
                "deductible_cents INTEGER NOT NULL,\n        "
                "premium_cents INTEGER NOT NULL,\n        "
                "starts_on TEXT NOT NULL,\n        "
                "ends_on TEXT NOT NULL,",
            ),
            entity_table(
                "policy_endorsement",
                "policy_id TEXT NOT NULL REFERENCES insurance_policy(id),\n        "
                "kind TEXT NOT NULL,\n        "
                "effective_on TEXT NOT NULL,\n        "
                "premium_delta_cents INTEGER NOT NULL,\n        "
                "new_sum_insured_cents INTEGER,\n        "
                "summary TEXT NOT NULL,",
            ),
            entity_table(
                "claim_notice",
                "policy_id TEXT NOT NULL REFERENCES insurance_policy(id),\n        "
                "incident_on TEXT NOT NULL,\n        "
                "notified_on TEXT NOT NULL,\n        "
                "reserve_cents INTEGER NOT NULL,\n        "
                "description TEXT NOT NULL,",
            ),
            entity_table(
                "claim_payment",
                "claim_id TEXT NOT NULL REFERENCES claim_notice(id),\n        "
                "kind TEXT NOT NULL,\n        "
                "amount_cents INTEGER NOT NULL,\n        "
                "paid_on TEXT,",
            ),
        ),
    ),
]
