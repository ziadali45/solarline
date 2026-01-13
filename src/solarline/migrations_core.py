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


def entity_table(name: str, columns: str) -> str:
    """CREATE TABLE for an entity: base columns, declared, stamps.

    The composed DDL is byte-identical to the literal form it
    replaced; shipped schema text does not change.
    """
    return (
        "\n    CREATE TABLE "
        + name
        + " (\n    "
        + _BASE_COLUMNS
        + "\n        "
        + columns
        + "\n    "
        + _STAMP_COLUMNS
        + ")"
    )


def entity_tables(*specs: str) -> tuple[str, ...]:
    """Entity tables from compact column specs, DDL byte-identical.

    Each spec is ``table field:kind ...`` where kind is ``t`` (text) or
    ``i`` (integer), NOT NULL unless suffixed ``?`` (nullable), or a
    reference written ``field>table`` (``field>?table`` nullable). A
    trailing ``~`` keeps the literal form whose column list ends at the
    comma, preserving shipped DDL byte for byte.
    The composed statements match the literal ``entity_table`` form
    exactly, so converting an era changes no shipped schema text.
    """
    tables = []
    for spec in specs:
        name, _, columns = spec.partition(" ")
        columns = columns.removesuffix(" ~")
        rendered = []
        for column in columns.split():
            if ">?" in column:
                field, _, target = column.partition(">?")
                rendered.append(f"{field} TEXT REFERENCES {target}(id)")
            elif ">" in column:
                field, _, target = column.partition(">")
                rendered.append(f"{field} TEXT NOT NULL REFERENCES {target}(id)")
            elif column.endswith((":int", ":i")):
                rendered.append(f"{column.rsplit(':', 1)[0]} INTEGER NOT NULL")
            elif column.endswith((":text", ":t")):
                rendered.append(f"{column.rsplit(':', 1)[0]} TEXT NOT NULL")
            elif column.endswith(":i?"):
                rendered.append(f"{column[:-3]} INTEGER")
            elif column.endswith(":t?"):
                rendered.append(f"{column[:-3]} TEXT")
            else:
                raise ValueError(f"unknown column spec {column!r} in {spec!r}")
        trailing = ",\n        "
        if spec.endswith(" ~"):
            trailing = ","
        tables.append(entity_table(name, ",\n        ".join(rendered) + trailing))
    return tuple(tables)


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
            entity_table(
                "staff",
                "full_name TEXT NOT NULL,\n        "
                "role TEXT NOT NULL,\n        "
                "email TEXT NOT NULL,",
            ),
            entity_table(
                "customer",
                "name TEXT NOT NULL,\n        "
                "kind TEXT NOT NULL,\n        "
                "email TEXT NOT NULL,\n        "
                "phone TEXT,\n        "
                "credit_limit_cents INTEGER NOT NULL,",
            ),
            entity_table(
                "site",
                "customer_id TEXT NOT NULL,\n        "
                "address TEXT NOT NULL,\n        "
                "latitude_microdeg INTEGER NOT NULL,\n        "
                "longitude_microdeg INTEGER NOT NULL,\n        "
                "mounting TEXT NOT NULL,\n        "
                "usable_area_m2 INTEGER NOT NULL,\n        "
                "grid_region TEXT NOT NULL,",
            ),
        ),
    ),
    (
        3,
        (
            entity_table(
                "survey",
                "site_id TEXT NOT NULL,\n        "
                "surveyor_id TEXT NOT NULL,\n        "
                "surveyed_on TEXT NOT NULL,\n        "
                "roof_pitch_deg INTEGER NOT NULL,\n        "
                "azimuth_deg INTEGER NOT NULL,\n        "
                "shading_loss_bp INTEGER NOT NULL,\n        "
                "structure TEXT NOT NULL,\n        "
                "notes TEXT,",
            ),
            entity_table(
                "yield_estimate",
                "site_id TEXT NOT NULL,\n        "
                "survey_id TEXT NOT NULL,\n        "
                "capacity_w INTEGER NOT NULL,\n        "
                "specific_yield_wh_per_w INTEGER NOT NULL,\n        "
                "system_loss_bp INTEGER NOT NULL,\n        "
                "annual_yield_wh INTEGER NOT NULL,\n        "
                "confidence_bp INTEGER NOT NULL,",
            ),
        ),
    ),
    (
        4,
        (
            entity_table(
                "panel_model",
                "manufacturer TEXT NOT NULL,\n        "
                "model_code TEXT NOT NULL,\n        "
                "watt_peak INTEGER NOT NULL,\n        "
                "area_cm2 INTEGER NOT NULL,\n        "
                "efficiency_bp INTEGER NOT NULL,\n        "
                "voc_mv INTEGER NOT NULL,\n        "
                "isc_ma INTEGER NOT NULL,\n        "
                "unit_price_cents INTEGER NOT NULL,\n        "
                "warranty_years INTEGER NOT NULL,",
            ),
            entity_table(
                "inverter_model",
                "manufacturer TEXT NOT NULL,\n        "
                "model_code TEXT NOT NULL,\n        "
                "rated_w INTEGER NOT NULL,\n        "
                "max_dc_v INTEGER NOT NULL,\n        "
                "mppt_count INTEGER NOT NULL,\n        "
                "peak_efficiency_bp INTEGER NOT NULL,\n        "
                "phase TEXT NOT NULL,\n        "
                "unit_price_cents INTEGER NOT NULL,\n        "
                "warranty_years INTEGER NOT NULL,",
            ),
            entity_table(
                "battery_model",
                "manufacturer TEXT NOT NULL,\n        "
                "model_code TEXT NOT NULL,\n        "
                "capacity_wh INTEGER NOT NULL,\n        "
                "max_discharge_w INTEGER NOT NULL,\n        "
                "depth_of_discharge_bp INTEGER NOT NULL,\n        "
                "cycle_life INTEGER NOT NULL,\n        "
                "chemistry TEXT NOT NULL,\n        "
                "unit_price_cents INTEGER NOT NULL,\n        "
                "warranty_years INTEGER NOT NULL,",
            ),
        ),
    ),
    (
        5,
        (
            entity_table(
                "quote",
                "customer_id TEXT NOT NULL,\n        "
                "site_id TEXT NOT NULL,\n        "
                "yield_estimate_id TEXT,\n        "
                "capacity_w INTEGER NOT NULL,\n        "
                "subtotal_cents INTEGER NOT NULL,\n        "
                "discount_bp INTEGER NOT NULL,\n        "
                "tax_bp INTEGER NOT NULL,\n        "
                "total_cents INTEGER NOT NULL,\n        "
                "valid_until TEXT NOT NULL,\n        "
                "finance TEXT NOT NULL,",
            ),
            entity_table(
                "quote_line",
                "quote_id TEXT NOT NULL,\n        "
                "kind TEXT NOT NULL,\n        "
                "description TEXT NOT NULL,\n        "
                "quantity INTEGER NOT NULL,\n        "
                "unit_price_cents INTEGER NOT NULL,\n        "
                "line_total_cents INTEGER NOT NULL,",
            ),
        ),
    ),
    (
        6,
        (
            entity_table(
                "permit",
                "site_id TEXT NOT NULL,\n        "
                "kind TEXT NOT NULL,\n        "
                "authority TEXT NOT NULL,\n        "
                "reference TEXT,\n        "
                "submitted_on TEXT,\n        "
                "expires_on TEXT,\n        "
                "fee_cents INTEGER NOT NULL,",
            ),
            entity_table(
                "grid_connection",
                "site_id TEXT NOT NULL,\n        "
                "network_operator TEXT NOT NULL,\n        "
                "export_limit_w INTEGER NOT NULL,\n        "
                "connection_type TEXT NOT NULL,\n        "
                "meter_point_id TEXT,\n        "
                "energised_on TEXT,\n        "
                "connection_fee_cents INTEGER NOT NULL,",
            ),
        ),
    ),
    (
        7,
        (
            entity_table(
                "project",
                "site_id TEXT NOT NULL,\n        "
                "quote_id TEXT,\n        "
                "manager_id TEXT NOT NULL,\n        "
                "capacity_w INTEGER NOT NULL,\n        "
                "planned_start TEXT NOT NULL,\n        "
                "planned_finish TEXT NOT NULL,\n        "
                "budget_cents INTEGER NOT NULL,\n        "
                "progress_bp INTEGER NOT NULL,",
            ),
            entity_table(
                "crew",
                "name TEXT NOT NULL,\n        "
                "lead_id TEXT NOT NULL,\n        "
                "size INTEGER NOT NULL,\n        "
                "specialism TEXT NOT NULL,",
            ),
            entity_table(
                "assignment",
                "project_id TEXT NOT NULL,\n        "
                "crew_id TEXT NOT NULL,\n        "
                "starts_on TEXT NOT NULL,\n        "
                "ends_on TEXT NOT NULL,\n        "
                "role TEXT NOT NULL,",
            ),
        ),
    ),
]
