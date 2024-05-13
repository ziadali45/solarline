"""Literal migration DDL, round-five era: community and charging.

New tables carry real foreign-key references where they point at an
entity.  Shipped DDL is never edited; a correction is a new
migration appended after these.
"""

from __future__ import annotations

from solarline.migrations_core import Migration, entity_table

MIGRATIONS_ROUND5: list[Migration] = [
    (
        28,
        (
            entity_table(
                "energy_community",
                "name TEXT NOT NULL,\n        "
                "region TEXT NOT NULL,\n        "
                "legal_form TEXT NOT NULL,\n        "
                "capacity_w INTEGER NOT NULL,\n        "
                "share_price_cents INTEGER NOT NULL,\n        "
                "founded_on TEXT NOT NULL,",
            ),
            entity_table(
                "community_member",
                "community_id TEXT NOT NULL REFERENCES energy_community(id),\n        "
                "customer_id TEXT NOT NULL REFERENCES customer(id),\n        "
                "shares INTEGER NOT NULL,\n        "
                "allocation_bp INTEGER NOT NULL,\n        "
                "joined_on TEXT NOT NULL,\n        "
                "exited_on TEXT,",
            ),
            entity_table(
                "allocation_period",
                "community_id TEXT NOT NULL REFERENCES energy_community(id),\n        "
                "period_start TEXT NOT NULL,\n        "
                "period_end TEXT NOT NULL,\n        "
                "generated_wh INTEGER NOT NULL,\n        "
                "allocated_wh INTEGER NOT NULL,\n        "
                "price_cents_per_kwh INTEGER NOT NULL,",
            ),
            entity_table(
                "member_bill",
                "member_id TEXT NOT NULL REFERENCES community_member(id),\n        "
                "period_id TEXT NOT NULL REFERENCES allocation_period(id),\n        "
                "energy_wh INTEGER NOT NULL,\n        "
                "amount_cents INTEGER NOT NULL,\n        "
                "issued_on TEXT NOT NULL,\n        "
                "due_on TEXT NOT NULL,\n        "
                "paid_on TEXT,",
            ),
        ),
    ),
    (
        29,
        (
            entity_table(
                "charge_point",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "code TEXT NOT NULL,\n        "
                "rated_w INTEGER NOT NULL,\n        "
                "connector TEXT NOT NULL,\n        "
                "installed_on TEXT NOT NULL,",
            ),
            entity_table(
                "charging_session",
                "charge_point_id TEXT NOT NULL REFERENCES charge_point(id),\n        "
                "customer_id TEXT NOT NULL REFERENCES customer(id),\n        "
                "started_on TEXT NOT NULL,\n        "
                "energy_wh INTEGER NOT NULL,\n        "
                "idle_minutes INTEGER NOT NULL,\n        "
                "amount_cents INTEGER NOT NULL,",
            ),
            entity_table(
                "roaming_partner",
                "name TEXT NOT NULL,\n        "
                "country_code TEXT NOT NULL,\n        "
                "fee_bp INTEGER NOT NULL,\n        "
                "joined_on TEXT NOT NULL,\n        "
                "ended_on TEXT,",
            ),
            entity_table(
                "charging_tariff",
                "partner_id TEXT REFERENCES roaming_partner(id),\n        "
                "name TEXT NOT NULL,\n        "
                "price_cents_per_kwh INTEGER NOT NULL,\n        "
                "idle_fee_cents_per_hour INTEGER NOT NULL,\n        "
                "valid_from TEXT NOT NULL,\n        "
                "valid_until TEXT NOT NULL,",
            ),
        ),
    ),
]
