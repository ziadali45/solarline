"""Literal migration DDL, round-two era: contracts onward.

Append-only like every era: shipped DDL is never edited, a correction
is a new migration version.
"""

from __future__ import annotations

from solarline.migrations_core import Migration, entity_table

MIGRATIONS_ROUND2: list[Migration] = [
    (
        16,
        (
            entity_table(
                "service_contract",
                "customer_id TEXT NOT NULL,\n        "
                "site_id TEXT NOT NULL,\n        "
                "tier TEXT NOT NULL,\n        "
                "annual_fee_cents INTEGER NOT NULL,\n        "
                "starts_on TEXT NOT NULL,\n        "
                "ends_on TEXT NOT NULL,\n        "
                "response_hours INTEGER NOT NULL,\n        "
                "availability_target_bp INTEGER NOT NULL,\n        "
                "included_visits INTEGER NOT NULL,\n        "
                "auto_renew INTEGER NOT NULL,",
            ),
            entity_table(
                "sla_credit",
                "contract_id TEXT NOT NULL,\n        "
                "period_start TEXT NOT NULL,\n        "
                "period_end TEXT NOT NULL,\n        "
                "measured_availability_bp INTEGER NOT NULL,\n        "
                "target_availability_bp INTEGER NOT NULL,\n        "
                "credit_cents INTEGER NOT NULL,\n        "
                "reason TEXT NOT NULL,",
            ),
            entity_table(
                "performance_guarantee",
                "contract_id TEXT NOT NULL,\n        "
                "guaranteed_yield_wh INTEGER NOT NULL,\n        "
                "measurement_years INTEGER NOT NULL,\n        "
                "shortfall_rate_bp INTEGER NOT NULL,\n        "
                "cap_cents INTEGER NOT NULL,\n        "
                "assessed_on TEXT NOT NULL,",
            ),
            entity_table(
                "contract_renewal",
                "contract_id TEXT NOT NULL,\n        "
                "offered_on TEXT NOT NULL,\n        "
                "new_ends_on TEXT NOT NULL,\n        "
                "new_annual_fee_cents INTEGER NOT NULL,\n        "
                "uplift_bp INTEGER NOT NULL,\n        "
                "offer_reference TEXT,",
            ),
        ),
    ),
]
