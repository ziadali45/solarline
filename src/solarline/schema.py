"""Append-only migrations with literal DDL, applied atomically.

Each migration is a version number and the exact statements that take
the database from the previous version to it. Shipped DDL is never
edited; a correction is a new migration.
"""

from __future__ import annotations

from solarline.errors import InputError
from solarline.store import Store

Migration = tuple[int, tuple[str, ...]]

_AUDIT_DDL = (
    """
    CREATE TABLE audit_log (
        seq INTEGER PRIMARY KEY AUTOINCREMENT,
        at TEXT NOT NULL,
        actor TEXT NOT NULL,
        entity TEXT NOT NULL,
        record_id TEXT NOT NULL,
        action TEXT NOT NULL,
        detail TEXT NOT NULL
    )
    """,
    "CREATE INDEX audit_entity_idx ON audit_log (entity, record_id)",
    "CREATE INDEX audit_actor_idx ON audit_log (actor, seq)",
)

MIGRATIONS: list[Migration] = [
    (1, _AUDIT_DDL),
    (
        2,
        (
            """
    CREATE TABLE staff (
        id TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        full_name TEXT NOT NULL,
        role TEXT NOT NULL,
        email TEXT NOT NULL,
        created_by TEXT NOT NULL,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )
    """,
            """
    CREATE TABLE customer (
        id TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        name TEXT NOT NULL,
        kind TEXT NOT NULL,
        email TEXT NOT NULL,
        phone TEXT,
        credit_limit_cents INTEGER NOT NULL,
        created_by TEXT NOT NULL,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )
    """,
            """
    CREATE TABLE site (
        id TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        customer_id TEXT NOT NULL,
        address TEXT NOT NULL,
        latitude_microdeg INTEGER NOT NULL,
        longitude_microdeg INTEGER NOT NULL,
        mounting TEXT NOT NULL,
        usable_area_m2 INTEGER NOT NULL,
        grid_region TEXT NOT NULL,
        created_by TEXT NOT NULL,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )
    """,
        ),
    ),
    (
        3,
        (
            """
    CREATE TABLE survey (
        id TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        site_id TEXT NOT NULL,
        surveyor_id TEXT NOT NULL,
        surveyed_on TEXT NOT NULL,
        roof_pitch_deg INTEGER NOT NULL,
        azimuth_deg INTEGER NOT NULL,
        shading_loss_bp INTEGER NOT NULL,
        structure TEXT NOT NULL,
        notes TEXT,
        created_by TEXT NOT NULL,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )
    """,
            """
    CREATE TABLE yield_estimate (
        id TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        site_id TEXT NOT NULL,
        survey_id TEXT NOT NULL,
        capacity_w INTEGER NOT NULL,
        specific_yield_wh_per_w INTEGER NOT NULL,
        system_loss_bp INTEGER NOT NULL,
        annual_yield_wh INTEGER NOT NULL,
        confidence_bp INTEGER NOT NULL,
        created_by TEXT NOT NULL,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )
    """,
        ),
    ),
    (
        4,
        (
            """
    CREATE TABLE panel_model (
        id TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        manufacturer TEXT NOT NULL,
        model_code TEXT NOT NULL,
        watt_peak INTEGER NOT NULL,
        area_cm2 INTEGER NOT NULL,
        efficiency_bp INTEGER NOT NULL,
        voc_mv INTEGER NOT NULL,
        isc_ma INTEGER NOT NULL,
        unit_price_cents INTEGER NOT NULL,
        warranty_years INTEGER NOT NULL,
        created_by TEXT NOT NULL,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )
    """,
            """
    CREATE TABLE inverter_model (
        id TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        manufacturer TEXT NOT NULL,
        model_code TEXT NOT NULL,
        rated_w INTEGER NOT NULL,
        max_dc_v INTEGER NOT NULL,
        mppt_count INTEGER NOT NULL,
        peak_efficiency_bp INTEGER NOT NULL,
        phase TEXT NOT NULL,
        unit_price_cents INTEGER NOT NULL,
        warranty_years INTEGER NOT NULL,
        created_by TEXT NOT NULL,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )
    """,
            """
    CREATE TABLE battery_model (
        id TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        manufacturer TEXT NOT NULL,
        model_code TEXT NOT NULL,
        capacity_wh INTEGER NOT NULL,
        max_discharge_w INTEGER NOT NULL,
        depth_of_discharge_bp INTEGER NOT NULL,
        cycle_life INTEGER NOT NULL,
        chemistry TEXT NOT NULL,
        unit_price_cents INTEGER NOT NULL,
        warranty_years INTEGER NOT NULL,
        created_by TEXT NOT NULL,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )
    """,
        ),
    ),
    (
        5,
        (
            """
    CREATE TABLE quote (
        id TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        customer_id TEXT NOT NULL,
        site_id TEXT NOT NULL,
        yield_estimate_id TEXT,
        capacity_w INTEGER NOT NULL,
        subtotal_cents INTEGER NOT NULL,
        discount_bp INTEGER NOT NULL,
        tax_bp INTEGER NOT NULL,
        total_cents INTEGER NOT NULL,
        valid_until TEXT NOT NULL,
        finance TEXT NOT NULL,
        created_by TEXT NOT NULL,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )
    """,
            """
    CREATE TABLE quote_line (
        id TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        quote_id TEXT NOT NULL,
        kind TEXT NOT NULL,
        description TEXT NOT NULL,
        quantity INTEGER NOT NULL,
        unit_price_cents INTEGER NOT NULL,
        line_total_cents INTEGER NOT NULL,
        created_by TEXT NOT NULL,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )
    """,
        ),
    ),
    (
        6,
        (
            """
    CREATE TABLE permit (
        id TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        site_id TEXT NOT NULL,
        kind TEXT NOT NULL,
        authority TEXT NOT NULL,
        reference TEXT,
        submitted_on TEXT,
        expires_on TEXT,
        fee_cents INTEGER NOT NULL,
        created_by TEXT NOT NULL,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )
    """,
            """
    CREATE TABLE grid_connection (
        id TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        site_id TEXT NOT NULL,
        network_operator TEXT NOT NULL,
        export_limit_w INTEGER NOT NULL,
        connection_type TEXT NOT NULL,
        meter_point_id TEXT,
        energised_on TEXT,
        connection_fee_cents INTEGER NOT NULL,
        created_by TEXT NOT NULL,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )
    """,
        ),
    ),
    (
        7,
        (
            """
    CREATE TABLE project (
        id TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        site_id TEXT NOT NULL,
        quote_id TEXT,
        manager_id TEXT NOT NULL,
        capacity_w INTEGER NOT NULL,
        planned_start TEXT NOT NULL,
        planned_finish TEXT NOT NULL,
        budget_cents INTEGER NOT NULL,
        progress_bp INTEGER NOT NULL,
        created_by TEXT NOT NULL,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )
    """,
            """
    CREATE TABLE crew (
        id TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        name TEXT NOT NULL,
        lead_id TEXT NOT NULL,
        size INTEGER NOT NULL,
        specialism TEXT NOT NULL,
        created_by TEXT NOT NULL,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )
    """,
            """
    CREATE TABLE assignment (
        id TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        project_id TEXT NOT NULL,
        crew_id TEXT NOT NULL,
        starts_on TEXT NOT NULL,
        ends_on TEXT NOT NULL,
        role TEXT NOT NULL,
        created_by TEXT NOT NULL,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )
    """,
        ),
    ),
    (
        8,
        (
            """
    CREATE TABLE commissioning_test (
        id TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        project_id TEXT NOT NULL,
        tester_id TEXT NOT NULL,
        kind TEXT NOT NULL,
        measured_value INTEGER NOT NULL,
        unit TEXT NOT NULL,
        pass_threshold INTEGER NOT NULL,
        tested_on TEXT NOT NULL,
        created_by TEXT NOT NULL,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )
    """,
            """
    CREATE TABLE inspection (
        id TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        site_id TEXT NOT NULL,
        inspector_id TEXT NOT NULL,
        kind TEXT NOT NULL,
        inspected_on TEXT NOT NULL,
        soiling_loss_bp INTEGER NOT NULL,
        hotspots_found INTEGER NOT NULL,
        findings TEXT,
        created_by TEXT NOT NULL,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )
    """,
        ),
    ),
    (
        9,
        (
            """
    CREATE TABLE telemetry_import (
        id TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        site_id TEXT NOT NULL,
        source TEXT NOT NULL,
        period_start TEXT NOT NULL,
        period_end TEXT NOT NULL,
        rows_received INTEGER NOT NULL,
        rows_accepted INTEGER NOT NULL,
        checksum TEXT,
        created_by TEXT NOT NULL,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )
    """,
            """
    CREATE TABLE meter_reading (
        id TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        site_id TEXT NOT NULL,
        channel TEXT NOT NULL,
        reading_on TEXT NOT NULL,
        energy_wh INTEGER NOT NULL,
        quality TEXT NOT NULL,
        created_by TEXT NOT NULL,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )
    """,
        ),
    ),
    (
        10,
        (
            """
    CREATE TABLE fault_ticket (
        id TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        site_id TEXT NOT NULL,
        category TEXT NOT NULL,
        severity TEXT NOT NULL,
        summary TEXT NOT NULL,
        reported_on TEXT NOT NULL,
        due_on TEXT NOT NULL,
        assignee_id TEXT,
        lost_yield_wh INTEGER NOT NULL,
        created_by TEXT NOT NULL,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )
    """,
            """
    CREATE TABLE maintenance_plan (
        id TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        site_id TEXT NOT NULL,
        kind TEXT NOT NULL,
        interval_days INTEGER NOT NULL,
        next_due_on TEXT NOT NULL,
        visit_price_cents INTEGER NOT NULL,
        created_by TEXT NOT NULL,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )
    """,
            """
    CREATE TABLE maintenance_visit (
        id TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        plan_id TEXT NOT NULL,
        crew_id TEXT,
        scheduled_on TEXT NOT NULL,
        completed_on TEXT,
        outcome TEXT,
        created_by TEXT NOT NULL,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )
    """,
        ),
    ),
    (
        11,
        (
            """
    CREATE TABLE warranty (
        id TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        site_id TEXT NOT NULL,
        component TEXT NOT NULL,
        manufacturer TEXT NOT NULL,
        serial_number TEXT,
        starts_on TEXT NOT NULL,
        expires_on TEXT NOT NULL,
        cover_limit_cents INTEGER NOT NULL,
        created_by TEXT NOT NULL,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )
    """,
            """
    CREATE TABLE rma (
        id TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        warranty_id TEXT NOT NULL,
        fault_summary TEXT NOT NULL,
        raised_on TEXT NOT NULL,
        manufacturer_reference TEXT,
        claim_value_cents INTEGER NOT NULL,
        created_by TEXT NOT NULL,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )
    """,
        ),
    ),
    (
        12,
        (
            """
    CREATE TABLE spare_part (
        id TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        sku TEXT NOT NULL,
        description TEXT NOT NULL,
        category TEXT NOT NULL,
        reorder_level INTEGER NOT NULL,
        unit_cost_cents INTEGER NOT NULL,
        created_by TEXT NOT NULL,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )
    """,
            """
    CREATE TABLE stock_movement (
        id TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        part_id TEXT NOT NULL,
        kind TEXT NOT NULL,
        quantity_delta INTEGER NOT NULL,
        moved_on TEXT NOT NULL,
        site_id TEXT,
        reference TEXT,
        created_by TEXT NOT NULL,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )
    """,
        ),
    ),
    (
        13,
        (
            """
    CREATE TABLE milestone (
        id TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        project_id TEXT NOT NULL,
        label TEXT NOT NULL,
        share_bp INTEGER NOT NULL,
        amount_cents INTEGER NOT NULL,
        due_on TEXT NOT NULL,
        trigger TEXT NOT NULL,
        created_by TEXT NOT NULL,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )
    """,
            """
    CREATE TABLE invoice (
        id TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        customer_id TEXT NOT NULL,
        milestone_id TEXT,
        number TEXT NOT NULL,
        subtotal_cents INTEGER NOT NULL,
        tax_bp INTEGER NOT NULL,
        total_cents INTEGER NOT NULL,
        issued_on TEXT NOT NULL,
        due_on TEXT NOT NULL,
        created_by TEXT NOT NULL,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )
    """,
            """
    CREATE TABLE payment (
        id TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        invoice_id TEXT NOT NULL,
        amount_cents INTEGER NOT NULL,
        received_on TEXT NOT NULL,
        method TEXT NOT NULL,
        reference TEXT,
        created_by TEXT NOT NULL,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )
    """,
        ),
    ),
    (
        14,
        (
            """
    CREATE TABLE document (
        id TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        site_id TEXT,
        kind TEXT NOT NULL,
        title TEXT NOT NULL,
        storage_ref TEXT NOT NULL,
        checksum TEXT,
        created_by TEXT NOT NULL,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )
    """,
            """
    CREATE TABLE task (
        id TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        title TEXT NOT NULL,
        site_id TEXT,
        assignee_id TEXT,
        due_on TEXT NOT NULL,
        priority TEXT NOT NULL,
        created_by TEXT NOT NULL,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )
    """,
            """
    CREATE TABLE safety_permit (
        id TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        project_id TEXT NOT NULL,
        kind TEXT NOT NULL,
        issued_by_id TEXT NOT NULL,
        valid_from TEXT NOT NULL,
        valid_until TEXT NOT NULL,
        risk_assessment_done INTEGER NOT NULL,
        created_by TEXT NOT NULL,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )
    """,
        ),
    ),
]


def schema_version(store: Store) -> int:
    row = store.query_one("PRAGMA user_version")
    return int(row["user_version"]) if row else 0


def check_contiguous(migrations: list[Migration]) -> None:
    versions = [version for version, _ in migrations]
    if versions != list(range(1, len(versions) + 1)):
        raise InputError("bad_schema", f"migration versions not contiguous: {versions}")


def migrate(store: Store) -> int:
    """Apply pending migrations in one transaction; return new version."""
    check_contiguous(MIGRATIONS)
    current = schema_version(store)
    pending = [(v, ddl) for v, ddl in MIGRATIONS if v > current]
    if not pending:
        return current
    with store.transaction():
        for version, statements in pending:
            for statement in statements:
                store.execute(statement)
            store.execute(f"PRAGMA user_version = {int(version)}")
    return schema_version(store)


def latest_version() -> int:
    return MIGRATIONS[-1][0] if MIGRATIONS else 0
