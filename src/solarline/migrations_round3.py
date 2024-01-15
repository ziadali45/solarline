"""Literal migration DDL, round-three era: returns onward.

New tables carry real foreign-key references: the store already
enables ``PRAGMA foreign_keys``, and round-three tables state their
parents in DDL so the database itself refuses orphan rows.  Earlier
eras keep engine-enforced references plus drift checks; rebuilding
forty-seven shipped tables to add REFERENCES would risk live data
for a guarantee the engine already proves on every write.
"""

from __future__ import annotations

from solarline.migrations_core import Migration, entity_table

MIGRATIONS_ROUND3: list[Migration] = [
    (
        19,
        (
            entity_table(
                "rma_shipment",
                "rma_id TEXT NOT NULL REFERENCES rma(id),\n        "
                "direction TEXT NOT NULL,\n        "
                "carrier TEXT NOT NULL,\n        "
                "tracking_reference TEXT NOT NULL,\n        "
                "shipped_on TEXT NOT NULL,\n        "
                "expected_on TEXT NOT NULL,\n        "
                "freight_cents INTEGER NOT NULL,\n        "
                "units INTEGER NOT NULL,",
            ),
            entity_table(
                "claim_assessment",
                "warranty_id TEXT NOT NULL REFERENCES warranty(id),\n        "
                "rma_id TEXT REFERENCES rma(id),\n        "
                "assessor_id TEXT NOT NULL REFERENCES staff(id),\n        "
                "assessed_on TEXT NOT NULL,\n        "
                "decision TEXT NOT NULL,\n        "
                "assessed_value_cents INTEGER NOT NULL,\n        "
                "deductible_cents INTEGER NOT NULL,\n        "
                "rationale TEXT NOT NULL,",
            ),
        ),
    ),
    (
        20,
        (
            entity_table(
                "dispatch_schedule",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "battery_model_id TEXT NOT NULL REFERENCES battery_model(id),\n        "
                "valid_from TEXT NOT NULL,\n        "
                "valid_until TEXT NOT NULL,\n        "
                "strategy TEXT NOT NULL,\n        "
                "charge_window_start_minute INTEGER NOT NULL,\n        "
                "discharge_window_start_minute INTEGER NOT NULL,\n        "
                "reserve_floor_bp INTEGER NOT NULL,\n        "
                "max_cycles_per_day INTEGER NOT NULL,",
            ),
            entity_table(
                "dispatch_event",
                "schedule_id TEXT NOT NULL REFERENCES dispatch_schedule(id),\n        "
                "event_on TEXT NOT NULL,\n        "
                "direction TEXT NOT NULL,\n        "
                "energy_wh INTEGER NOT NULL,\n        "
                "peak_power_w INTEGER NOT NULL,\n        "
                "starting_soc_bp INTEGER NOT NULL,\n        "
                "ending_soc_bp INTEGER NOT NULL,\n        "
                "revenue_cents INTEGER NOT NULL,\n        "
                "trigger TEXT NOT NULL,",
            ),
        ),
    ),
    (
        21,
        (
            entity_table(
                "portal_access",
                "customer_id TEXT NOT NULL REFERENCES customer(id),\n        "
                "contact_email TEXT NOT NULL,\n        "
                "scope TEXT NOT NULL,\n        "
                "granted_on TEXT NOT NULL,\n        "
                "expires_on TEXT NOT NULL,\n        "
                "mfa_enrolled INTEGER NOT NULL,",
            ),
            entity_table(
                "portal_export",
                "customer_id TEXT NOT NULL REFERENCES customer(id),\n        "
                "site_id TEXT REFERENCES site(id),\n        "
                "kind TEXT NOT NULL,\n        "
                "period_start TEXT NOT NULL,\n        "
                "period_end TEXT NOT NULL,\n        "
                "row_count INTEGER NOT NULL,\n        "
                "checksum TEXT NOT NULL,\n        "
                "generated_on TEXT NOT NULL,",
            ),
        ),
    ),
    (
        22,
        (
            entity_table(
                "cleaning_visit",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "crew_id TEXT REFERENCES crew(id),\n        "
                "scheduled_on TEXT NOT NULL,\n        "
                "completed_on TEXT,\n        "
                "method TEXT NOT NULL,\n        "
                "water_litres INTEGER NOT NULL,\n        "
                "soiling_before_bp INTEGER NOT NULL,\n        "
                "soiling_after_bp INTEGER,\n        "
                "cost_cents INTEGER NOT NULL,",
            ),
            entity_table(
                "vegetation_survey",
                "site_id TEXT NOT NULL REFERENCES site(id),\n        "
                "surveyor_id TEXT NOT NULL REFERENCES staff(id),\n        "
                "surveyed_on TEXT NOT NULL,\n        "
                "max_height_mm INTEGER NOT NULL,\n        "
                "shading_loss_bp INTEGER NOT NULL,\n        "
                "action TEXT NOT NULL,\n        "
                "next_survey_on TEXT NOT NULL,",
            ),
        ),
    ),
    (
        23,
        (
            entity_table(
                "import_run",
                "entity_name TEXT NOT NULL,\n        "
                "source TEXT NOT NULL,\n        "
                "started_on TEXT NOT NULL,\n        "
                "rows_received INTEGER NOT NULL,\n        "
                "rows_imported INTEGER NOT NULL,\n        "
                "rows_quarantined INTEGER NOT NULL,",
            ),
            entity_table(
                "quarantine_record",
                "run_id TEXT NOT NULL REFERENCES import_run(id),\n        "
                "entity_name TEXT NOT NULL,\n        "
                "record_ref TEXT NOT NULL,\n        "
                "error_code TEXT NOT NULL,\n        "
                "detail TEXT NOT NULL,",
            ),
        ),
    ),
]
