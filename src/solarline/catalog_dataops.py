"""Data operations: import lineage and quarantined rows.

Every import leaves a run record with received/imported/quarantined
counts, and every rejected row lands in quarantine with its error
code, so a partial import can be reviewed and replayed instead of
reconstructed from terminal output.
"""

from __future__ import annotations

from solarline import declarations

IMPORT_RUN = declarations.Entity(
    name="import_run",
    fields=(
        declarations.text("entity_name"),
        declarations.text("source"),
        declarations.day("started_on"),
        declarations.integer("rows_received", minimum=0),
        declarations.integer("rows_imported", minimum=0),
        declarations.integer("rows_quarantined", minimum=0),
    ),
    states=("running", "completed", "partial", "failed", "cancelled"),
    transitions={
        "running": ("completed", "partial", "failed", "cancelled"),
        "completed": (),
        "partial": (),
        "failed": (),
        "cancelled": (),
    },
    readonly_fields=("entity_name", "source"),
    summary_fields=("entity_name", "started_on", "rows_imported", "rows_quarantined"),
)

QUARANTINE_RECORD = declarations.Entity(
    name="quarantine_record",
    fields=(
        declarations.ref("run_id", "import_run"),
        declarations.text("entity_name"),
        declarations.text("record_ref"),
        declarations.text("error_code"),
        declarations.text("detail"),
    ),
    states=("quarantined", "reviewed", "replayed", "discarded", "cancelled"),
    transitions={
        "quarantined": ("reviewed", "discarded", "cancelled"),
        "reviewed": ("replayed", "discarded"),
        "replayed": (),
        "discarded": (),
        "cancelled": (),
    },
    readonly_fields=("run_id", "entity_name", "record_ref"),
    summary_fields=("entity_name", "record_ref", "error_code"),
)

ENTITIES = (IMPORT_RUN, QUARANTINE_RECORD)
