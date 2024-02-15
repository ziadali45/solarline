"""Data operations: import lineage and quarantined rows.

Every import leaves a run record with received/imported/quarantined
counts, and every rejected row lands in quarantine with its error
code, so a partial import can be reviewed and replayed instead of
reconstructed from terminal output.
"""

from __future__ import annotations

from solarline.declarations import Entity, day, integer, ref, text

IMPORT_RUN = Entity(
    name="import_run",
    fields=(
        text("entity_name"),
        text("source"),
        day("started_on"),
        integer("rows_received", minimum=0),
        integer("rows_imported", minimum=0),
        integer("rows_quarantined", minimum=0),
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

QUARANTINE_RECORD = Entity(
    name="quarantine_record",
    fields=(
        ref("run_id", "import_run"),
        text("entity_name"),
        text("record_ref"),
        text("error_code"),
        text("detail"),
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
