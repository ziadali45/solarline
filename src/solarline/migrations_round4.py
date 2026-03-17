"""Literal migration DDL, round-four era: sequences onward.

New tables carry real foreign-key references where they point at an
entity.  The sequence table is infrastructure, not an entity: it
hands out monotonic numbers inside the caller's write transaction so
generated identifiers never derive from a row count that a deletion
could rewind."""

from __future__ import annotations

from solarline.migrations_core import Migration, entity_tables

MIGRATIONS_ROUND4: list[Migration] = [
    (
        24,
        (
            """
            CREATE TABLE id_sequence (
                name TEXT PRIMARY KEY,
                next_value INTEGER NOT NULL
            )
            """
            + "INSERT INTO id_sequence (name, next_value) "
            "SELECT 'import_run', COUNT(*) + 1 FROM import_run",
        ),
    ),
    (
        25,
        entity_tables(
            "lead customer_id>?customer contact_name:t email:t source:t "
            "estimated_capacity_w:i score_bp:i owner_id>staff received_on:t "
            "next_action_on:t? ~",
            "opportunity lead_id>lead customer_id>customer owner_id>staff value_cents:i "
            "probability_bp:i capacity_w:i expected_close_on:t ~",
            "sales_activity opportunity_id>?opportunity lead_id>?lead owner_id>staff kind:t "
            "due_on:t completed_on:t? outcome:t? ~",
            "campaign name:t channel:t budget_cents:i spent_cents:i target_leads:i "
            "starts_on:t ends_on:t ~",
        ),
    ),
    (
        26,
        entity_tables(
            "asset_component asset_id>installed_asset kind:t serial_number:t? "
            "installed_on:t expected_life_days:i replacement_cost_cents:i ~",
            "asset_transfer asset_id>installed_asset from_site_id>site to_site_id>site "
            "moved_on:t reason:t transport_cost_cents:i ~",
            "asset_retirement asset_id>installed_asset retired_on:t method:t "
            "residual_value_cents:i disposal_cost_cents:i certificate_reference:t? ~",
            "asset_valuation asset_id>installed_asset valuer_id>staff valued_on:t "
            "book_value_cents:i market_value_cents:i basis:t ~",
        ),
    ),
    (
        27,
        entity_tables(
            "tariff_plan customer_id>customer supplier_name:t plan_code:t "
            "standing_charge_cents_per_day:i export_price_cents_per_kwh:i valid_from:t "
            "valid_until:t ~",
            "tariff_period plan_id>tariff_plan window:t starts_minute:i ends_minute:i "
            "import_price_cents_per_kwh:i ~",
            "optimisation_run site_id>site plan_id>tariff_plan strategy:t period_start:t "
            "period_end:t baseline_cost_cents:i optimised_cost_cents:i shifted_wh:i ~",
            "savings_commitment run_id>optimisation_run customer_id>customer "
            "committed_saving_cents:i measured_saving_cents:i? confidence_bp:i "
            "committed_on:t measured_on:t? ~",
        ),
    ),
]
