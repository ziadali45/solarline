"""Literal migration DDL, round-three era: returns onward.

New tables carry real foreign-key references: the store already
enables ``PRAGMA foreign_keys``, and round-three tables state their
parents in DDL so the database itself refuses orphan rows.  Earlier
eras keep engine-enforced references plus drift checks; rebuilding
forty-seven shipped tables to add REFERENCES would risk live data
for a guarantee the engine already proves on every write."""

from __future__ import annotations

from solarline.migrations_core import Migration, entity_tables

MIGRATIONS_ROUND3: list[Migration] = [
    (
        19,
        entity_tables(
            "rma_shipment rma_id>rma direction:t carrier:t tracking_reference:t "
            "shipped_on:t expected_on:t freight_cents:i units:i ~",
            "claim_assessment warranty_id>warranty rma_id>?rma assessor_id>staff "
            "assessed_on:t decision:t assessed_value_cents:i deductible_cents:i rationale:t "
            "~",
        ),
    ),
    (
        20,
        entity_tables(
            "dispatch_schedule site_id>site battery_model_id>battery_model valid_from:t "
            "valid_until:t strategy:t charge_window_start_minute:i "
            "discharge_window_start_minute:i reserve_floor_bp:i max_cycles_per_day:i ~",
            "dispatch_event schedule_id>dispatch_schedule event_on:t direction:t "
            "energy_wh:i peak_power_w:i starting_soc_bp:i ending_soc_bp:i revenue_cents:i "
            "trigger:t ~",
        ),
    ),
    (
        21,
        entity_tables(
            "portal_access customer_id>customer contact_email:t scope:t granted_on:t "
            "expires_on:t mfa_enrolled:i ~",
            "portal_export customer_id>customer site_id>?site kind:t period_start:t "
            "period_end:t row_count:i checksum:t generated_on:t ~",
        ),
    ),
    (
        22,
        entity_tables(
            "cleaning_visit site_id>site crew_id>?crew scheduled_on:t completed_on:t? "
            "method:t water_litres:i soiling_before_bp:i soiling_after_bp:i? cost_cents:i ~",
            "vegetation_survey site_id>site surveyor_id>staff surveyed_on:t max_height_mm:i "
            "shading_loss_bp:i action:t next_survey_on:t ~",
        ),
    ),
    (
        23,
        entity_tables(
            "import_run entity_name:t source:t started_on:t rows_received:i rows_imported:i "
            "rows_quarantined:i ~",
            "quarantine_record run_id>import_run entity_name:t record_ref:t error_code:t "
            "detail:t ~",
        ),
    ),
]
