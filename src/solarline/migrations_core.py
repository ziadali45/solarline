"""Literal migration DDL, first era: people through projects.

Each migration is a version number and the exact statements that take
the database from the previous version to it. Shipped DDL is never
edited; a correction is a new migration.
"""

from __future__ import annotations

Migration = tuple[int, tuple[str, ...]]

# Base and stamp columns every entity table carries, stated once.
_BASE_COLUMNS = "id TEXT PRIMARY KEY, state TEXT NOT NULL, "
_STAMP_COLUMNS = "created_by TEXT NOT NULL, created_at TEXT NOT NULL, updated_at TEXT NOT NULL"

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

MIGRATIONS_CORE: list[Migration] = [
    (1, _AUDIT_DDL),
    (
        2,
        (
            """
    CREATE TABLE staff (
    """
            + _BASE_COLUMNS
            + """
        full_name TEXT NOT NULL,
        role TEXT NOT NULL,
        email TEXT NOT NULL,
    """
            + _STAMP_COLUMNS
            + ")",
            """
    CREATE TABLE customer (
    """
            + _BASE_COLUMNS
            + """
        name TEXT NOT NULL,
        kind TEXT NOT NULL,
        email TEXT NOT NULL,
        phone TEXT,
        credit_limit_cents INTEGER NOT NULL,
    """
            + _STAMP_COLUMNS
            + ")",
            """
    CREATE TABLE site (
    """
            + _BASE_COLUMNS
            + """
        customer_id TEXT NOT NULL,
        address TEXT NOT NULL,
        latitude_microdeg INTEGER NOT NULL,
        longitude_microdeg INTEGER NOT NULL,
        mounting TEXT NOT NULL,
        usable_area_m2 INTEGER NOT NULL,
        grid_region TEXT NOT NULL,
    """
            + _STAMP_COLUMNS
            + ")",
        ),
    ),
    (
        3,
        (
            """
    CREATE TABLE survey (
    """
            + _BASE_COLUMNS
            + """
        site_id TEXT NOT NULL,
        surveyor_id TEXT NOT NULL,
        surveyed_on TEXT NOT NULL,
        roof_pitch_deg INTEGER NOT NULL,
        azimuth_deg INTEGER NOT NULL,
        shading_loss_bp INTEGER NOT NULL,
        structure TEXT NOT NULL,
        notes TEXT,
    """
            + _STAMP_COLUMNS
            + ")",
            """
    CREATE TABLE yield_estimate (
    """
            + _BASE_COLUMNS
            + """
        site_id TEXT NOT NULL,
        survey_id TEXT NOT NULL,
        capacity_w INTEGER NOT NULL,
        specific_yield_wh_per_w INTEGER NOT NULL,
        system_loss_bp INTEGER NOT NULL,
        annual_yield_wh INTEGER NOT NULL,
        confidence_bp INTEGER NOT NULL,
    """
            + _STAMP_COLUMNS
            + ")",
        ),
    ),
    (
        4,
        (
            """
    CREATE TABLE panel_model (
    """
            + _BASE_COLUMNS
            + """
        manufacturer TEXT NOT NULL,
        model_code TEXT NOT NULL,
        watt_peak INTEGER NOT NULL,
        area_cm2 INTEGER NOT NULL,
        efficiency_bp INTEGER NOT NULL,
        voc_mv INTEGER NOT NULL,
        isc_ma INTEGER NOT NULL,
        unit_price_cents INTEGER NOT NULL,
        warranty_years INTEGER NOT NULL,
    """
            + _STAMP_COLUMNS
            + ")",
            """
    CREATE TABLE inverter_model (
    """
            + _BASE_COLUMNS
            + """
        manufacturer TEXT NOT NULL,
        model_code TEXT NOT NULL,
        rated_w INTEGER NOT NULL,
        max_dc_v INTEGER NOT NULL,
        mppt_count INTEGER NOT NULL,
        peak_efficiency_bp INTEGER NOT NULL,
        phase TEXT NOT NULL,
        unit_price_cents INTEGER NOT NULL,
        warranty_years INTEGER NOT NULL,
    """
            + _STAMP_COLUMNS
            + ")",
            """
    CREATE TABLE battery_model (
    """
            + _BASE_COLUMNS
            + """
        manufacturer TEXT NOT NULL,
        model_code TEXT NOT NULL,
        capacity_wh INTEGER NOT NULL,
        max_discharge_w INTEGER NOT NULL,
        depth_of_discharge_bp INTEGER NOT NULL,
        cycle_life INTEGER NOT NULL,
        chemistry TEXT NOT NULL,
        unit_price_cents INTEGER NOT NULL,
        warranty_years INTEGER NOT NULL,
    """
            + _STAMP_COLUMNS
            + ")",
        ),
    ),
    (
        5,
        (
            """
    CREATE TABLE quote (
    """
            + _BASE_COLUMNS
            + """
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
    """
            + _STAMP_COLUMNS
            + ")",
            """
    CREATE TABLE quote_line (
    """
            + _BASE_COLUMNS
            + """
        quote_id TEXT NOT NULL,
        kind TEXT NOT NULL,
        description TEXT NOT NULL,
        quantity INTEGER NOT NULL,
        unit_price_cents INTEGER NOT NULL,
        line_total_cents INTEGER NOT NULL,
    """
            + _STAMP_COLUMNS
            + ")",
        ),
    ),
    (
        6,
        (
            """
    CREATE TABLE permit (
    """
            + _BASE_COLUMNS
            + """
        site_id TEXT NOT NULL,
        kind TEXT NOT NULL,
        authority TEXT NOT NULL,
        reference TEXT,
        submitted_on TEXT,
        expires_on TEXT,
        fee_cents INTEGER NOT NULL,
    """
            + _STAMP_COLUMNS
            + ")",
            """
    CREATE TABLE grid_connection (
    """
            + _BASE_COLUMNS
            + """
        site_id TEXT NOT NULL,
        network_operator TEXT NOT NULL,
        export_limit_w INTEGER NOT NULL,
        connection_type TEXT NOT NULL,
        meter_point_id TEXT,
        energised_on TEXT,
        connection_fee_cents INTEGER NOT NULL,
    """
            + _STAMP_COLUMNS
            + ")",
        ),
    ),
    (
        7,
        (
            """
    CREATE TABLE project (
    """
            + _BASE_COLUMNS
            + """
        site_id TEXT NOT NULL,
        quote_id TEXT,
        manager_id TEXT NOT NULL,
        capacity_w INTEGER NOT NULL,
        planned_start TEXT NOT NULL,
        planned_finish TEXT NOT NULL,
        budget_cents INTEGER NOT NULL,
        progress_bp INTEGER NOT NULL,
    """
            + _STAMP_COLUMNS
            + ")",
            """
    CREATE TABLE crew (
    """
            + _BASE_COLUMNS
            + """
        name TEXT NOT NULL,
        lead_id TEXT NOT NULL,
        size INTEGER NOT NULL,
        specialism TEXT NOT NULL,
    """
            + _STAMP_COLUMNS
            + ")",
            """
    CREATE TABLE assignment (
    """
            + _BASE_COLUMNS
            + """
        project_id TEXT NOT NULL,
        crew_id TEXT NOT NULL,
        starts_on TEXT NOT NULL,
        ends_on TEXT NOT NULL,
        role TEXT NOT NULL,
    """
            + _STAMP_COLUMNS
            + ")",
        ),
    ),
]
