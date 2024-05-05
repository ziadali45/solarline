"""Literal migration DDL, round-four era: sequences onward.

New tables carry real foreign-key references where they point at an
entity.  The sequence table is infrastructure, not an entity: it
hands out monotonic numbers inside the caller's write transaction so
generated identifiers never derive from a row count that a deletion
could rewind.
"""

from __future__ import annotations

from solarline.migrations_core import Migration, entity_table

MIGRATIONS_ROUND4: list[Migration] = [
    (
        24,
        (
            """
    CREATE TABLE id_sequence (
        name TEXT PRIMARY KEY,
        next_value INTEGER NOT NULL
    )
    """,
            "INSERT INTO id_sequence (name, next_value) "
            "SELECT 'import_run', COUNT(*) + 1 FROM import_run",
        ),
    ),
    (
        25,
        (
            entity_table(
                "lead",
                "customer_id TEXT REFERENCES customer(id),\n        "
                "contact_name TEXT NOT NULL,\n        "
                "email TEXT NOT NULL,\n        "
                "source TEXT NOT NULL,\n        "
                "estimated_capacity_w INTEGER NOT NULL,\n        "
                "score_bp INTEGER NOT NULL,\n        "
                "owner_id TEXT NOT NULL REFERENCES staff(id),\n        "
                "received_on TEXT NOT NULL,\n        "
                "next_action_on TEXT,",
            ),
            entity_table(
                "opportunity",
                "lead_id TEXT NOT NULL REFERENCES lead(id),\n        "
                "customer_id TEXT NOT NULL REFERENCES customer(id),\n        "
                "owner_id TEXT NOT NULL REFERENCES staff(id),\n        "
                "value_cents INTEGER NOT NULL,\n        "
                "probability_bp INTEGER NOT NULL,\n        "
                "capacity_w INTEGER NOT NULL,\n        "
                "expected_close_on TEXT NOT NULL,",
            ),
            entity_table(
                "sales_activity",
                "opportunity_id TEXT REFERENCES opportunity(id),\n        "
                "lead_id TEXT REFERENCES lead(id),\n        "
                "owner_id TEXT NOT NULL REFERENCES staff(id),\n        "
                "kind TEXT NOT NULL,\n        "
                "due_on TEXT NOT NULL,\n        "
                "completed_on TEXT,\n        "
                "outcome TEXT,",
            ),
            entity_table(
                "campaign",
                "name TEXT NOT NULL,\n        "
                "channel TEXT NOT NULL,\n        "
                "budget_cents INTEGER NOT NULL,\n        "
                "spent_cents INTEGER NOT NULL,\n        "
                "target_leads INTEGER NOT NULL,\n        "
                "starts_on TEXT NOT NULL,\n        "
                "ends_on TEXT NOT NULL,",
            ),
        ),
    ),
    (
        26,
        (
            entity_table(
                "asset_component",
                "asset_id TEXT NOT NULL REFERENCES installed_asset(id),\n        "
                "kind TEXT NOT NULL,\n        "
                "serial_number TEXT,\n        "
                "installed_on TEXT NOT NULL,\n        "
                "expected_life_days INTEGER NOT NULL,\n        "
                "replacement_cost_cents INTEGER NOT NULL,",
            ),
            entity_table(
                "asset_transfer",
                "asset_id TEXT NOT NULL REFERENCES installed_asset(id),\n        "
                "from_site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "to_site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "moved_on TEXT NOT NULL,\n        "
                "reason TEXT NOT NULL,\n        "
                "transport_cost_cents INTEGER NOT NULL,",
            ),
            entity_table(
                "asset_retirement",
                "asset_id TEXT NOT NULL REFERENCES installed_asset(id),\n        "
                "retired_on TEXT NOT NULL,\n        "
                "method TEXT NOT NULL,\n        "
                "residual_value_cents INTEGER NOT NULL,\n        "
                "disposal_cost_cents INTEGER NOT NULL,\n        "
                "certificate_reference TEXT,",
            ),
            entity_table(
                "asset_valuation",
                "asset_id TEXT NOT NULL REFERENCES installed_asset(id),\n        "
                "valuer_id TEXT NOT NULL REFERENCES staff(id),\n        "
                "valued_on TEXT NOT NULL,\n        "
                "book_value_cents INTEGER NOT NULL,\n        "
                "market_value_cents INTEGER NOT NULL,\n        "
                "basis TEXT NOT NULL,",
            ),
        ),
    ),
    (
        27,
        (
            entity_table(
                "tariff_plan",
                "customer_id TEXT NOT NULL REFERENCES customer(id),\n        "
                "supplier_name TEXT NOT NULL,\n        "
                "plan_code TEXT NOT NULL,\n        "
                "standing_charge_cents_per_day INTEGER NOT NULL,\n        "
                "export_price_cents_per_kwh INTEGER NOT NULL,\n        "
                "valid_from TEXT NOT NULL,\n        "
                "valid_until TEXT NOT NULL,",
            ),
            entity_table(
                "tariff_period",
                "plan_id TEXT NOT NULL REFERENCES tariff_plan(id),\n        "
                "window TEXT NOT NULL,\n        "
                "starts_minute INTEGER NOT NULL,\n        "
                "ends_minute INTEGER NOT NULL,\n        "
                "import_price_cents_per_kwh INTEGER NOT NULL,",
            ),
            entity_table(
                "optimisation_run",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "plan_id TEXT NOT NULL REFERENCES tariff_plan(id),\n        "
                "strategy TEXT NOT NULL,\n        "
                "period_start TEXT NOT NULL,\n        "
                "period_end TEXT NOT NULL,\n        "
                "baseline_cost_cents INTEGER NOT NULL,\n        "
                "optimised_cost_cents INTEGER NOT NULL,\n        "
                "shifted_wh INTEGER NOT NULL,",
            ),
            entity_table(
                "savings_commitment",
                "run_id TEXT NOT NULL REFERENCES optimisation_run(id),\n        "
                "customer_id TEXT NOT NULL REFERENCES customer(id),\n        "
                "committed_saving_cents INTEGER NOT NULL,\n        "
                "measured_saving_cents INTEGER,\n        "
                "confidence_bp INTEGER NOT NULL,\n        "
                "committed_on TEXT NOT NULL,\n        "
                "measured_on TEXT,",
            ),
        ),
    ),
]
