"""Import and export of entity records as JSON.

Export refuses past a stated cap instead of truncating silently.
Import runs in one transaction with a savepoint per row: good rows
land, bad rows are reported with their error code, and the answer is
partial (exit 1 at the CLI) when any row fails.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from solarline import audit, contracts, permissions
from solarline.engine import Engine
from solarline.errors import DomainError, InputError, RefusalError
from solarline.validation import format_cents

EXPORT_CAP = 100_000
IMPORT_CAP_BYTES = 10_000_000


def export_entity(engine: Engine, entity_name: str, actor: str | None) -> dict[str, Any]:
    entity = engine.catalog.get(entity_name)
    permissions.authorize_read(engine.store, actor)
    total = engine.store.count_rows(entity.table)
    if total > EXPORT_CAP:
        raise RefusalError(
            "export_too_large", f"{entity.name} has {total} rows, cap is {EXPORT_CAP}"
        )
    rows = engine.store.list_rows(entity.table, None, EXPORT_CAP, 0)
    return {"entity": entity.name, "count": len(rows), "records": rows}


def write_export(engine: Engine, entity_name: str, path: str, actor: str | None) -> dict[str, Any]:
    payload = export_entity(engine, entity_name, actor)
    Path(path).write_text(json.dumps(payload, indent=2, sort_keys=True, default=str))
    return {"entity": entity_name, "count": payload["count"], "path": path}


def import_records(
    engine: Engine,
    entity_name: str,
    records: list[dict[str, Any]],
    actor: str,
    source: str = "api",
) -> dict[str, Any]:
    entity = engine.catalog.get(entity_name)
    actor = audit.require_actor(actor)
    permissions.authorize(engine.store, actor, entity.create_permission)
    imported: list[str] = []
    failures: list[dict[str, Any]] = []
    with engine.store.transaction():
        run_id = f"import-{entity.name}-{engine.store.next_sequence('import_run')}"
        engine.create(
            "import_run",
            run_id,
            {
                "entity_name": entity.name,
                "source": source,
                "started_on": audit.now_iso()[:10],
                "rows_received": str(len(records)),
                "rows_imported": "0",
                "rows_quarantined": "0",
            },
            actor,
        )
        for index, record in enumerate(records):
            record_id = str(record.get("id", ""))
            raw = {
                key: str(value)
                for key, value in record.items()
                if key not in ("id", "state", "created_by", "created_at", "updated_at")
                and value is not None
            }
            violations = contracts.validate_record(entity, record)
            if violations:
                failures.append(
                    {
                        "index": index,
                        "id": record_id,
                        "code": "schema_violation",
                        "message": "; ".join(f"{v['field']}: {v['message']}" for v in violations),
                        "violations": violations,
                    }
                )
                continue
            try:
                # Cents round-trip as decimal strings at the boundary;
                # a malformed value fails this row, not the import.
                for field in entity.fields:
                    if field.kind == "cents" and field.name in raw:
                        try:
                            cents = int(raw[field.name])
                        except ValueError:
                            raise InputError(
                                "bad_value",
                                f"{field.name} is not integer cents: {raw[field.name]}",
                            ) from None
                        raw[field.name] = format_cents(cents)
                with engine.store.savepoint(f"import_row_{index}"):
                    engine.create(entity.name, record_id, raw, actor)
                imported.append(record_id)
            except DomainError as error:
                failures.append(
                    {"index": index, "id": record_id, "code": error.code, "message": error.message}
                )
        for index, failure in enumerate(failures):
            engine.create(
                "quarantine_record",
                f"{run_id}-q{index + 1}",
                {
                    "run_id": run_id,
                    "entity_name": entity.name,
                    "record_ref": str(failure["id"] or failure["index"]),
                    "error_code": str(failure["code"]),
                    "detail": str(failure["message"])[:500],
                },
                actor,
            )
        engine.update(
            "import_run",
            run_id,
            {
                "rows_imported": str(len(imported)),
                "rows_quarantined": str(len(failures)),
            },
            actor,
        )
        outcome = "completed" if not failures else "partial" if imported else "failed"
        engine.transition("import_run", run_id, outcome, actor)
    return {"entity": entity.name, "run_id": run_id, "imported": imported, "failures": failures}


def read_import(engine: Engine, entity_name: str, path: str, actor: str) -> dict[str, Any]:
    source = Path(path)
    if not source.exists():
        raise InputError("bad_value", f"import file not found: {path}")
    if source.stat().st_size > IMPORT_CAP_BYTES:
        raise RefusalError(
            "import_too_large",
            f"import file exceeds {IMPORT_CAP_BYTES} bytes; split it instead",
        )
    try:
        payload = json.loads(source.read_text())
    except json.JSONDecodeError as error:
        raise InputError("bad_value", f"import file is not JSON: {error}") from None
    records = payload.get("records") if isinstance(payload, dict) else payload
    if not isinstance(records, list):
        raise InputError("bad_value", "import payload needs a records list")
    return import_records(engine, entity_name, records, actor, source=path)
