"""Data contracts for imported records, declared once per entity.

Every entity declaration generates a JSON Schema (draft 2020-12) for
the records that may be imported into it.  Import validates each row
against the contract before any write is attempted, so a malformed
feed is quarantined row by row with the exact field path that broke
the contract instead of failing deep inside the engine or, worse,
landing half-parsed.  The schema is generated from the same
declaration the store and CLI use, so it cannot drift from the
record shape it guards.
"""

from __future__ import annotations

from typing import Any

from jsonschema import Draft202012Validator

from solarline import declarations

SYSTEM_FIELDS = ("state", "created_by", "created_at", "updated_at")

_INTEGER_TEXT = {"type": "string", "pattern": r"^-?\d+$"}
_DATE_TEXT = {"type": "string", "pattern": r"^\d{4}-\d{2}-\d{2}$"}


def _field_schema(field: declarations.Field) -> dict[str, Any]:
    """JSON Schema fragment for one declared field kind."""
    if field.kind == "enum":
        return {"type": "string", "enum": list(field.choices)}
    if field.kind == "date":
        return dict(_DATE_TEXT)
    if field.kind == "bool":
        return {"anyOf": [{"type": "boolean"}, {"enum": ["true", "false"]}]}
    if field.kind in ("int", "cents", "bp"):
        schema: dict[str, Any] = {"anyOf": [{"type": "integer"}, dict(_INTEGER_TEXT)]}
        if field.kind == "bp":
            schema = {
                "anyOf": [
                    {"type": "integer", "minimum": 0, "maximum": 10_000},
                    {"type": "string", "pattern": r"^\d{1,5}$"},
                ]
            }
        return schema
    return {"type": "string", "minLength": 1}


def schema_for_entity(entity: declarations.Entity) -> dict[str, Any]:
    """The import contract for one entity, generated from its declaration."""
    properties: dict[str, Any] = {
        "id": {"type": "string", "pattern": r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$"}
    }
    for field in entity.fields:
        fragment = _field_schema(field)
        if not field.required:
            # Exported records carry explicit nulls for absent optionals.
            fragment = {"anyOf": [fragment, {"type": "null"}]}
        properties[field.name] = fragment
    for name in SYSTEM_FIELDS:
        properties[name] = {"type": ["string", "null"]}
    required = ["id"] + [field.name for field in entity.fields if field.required]
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "title": f"{entity.name} import record",
        "type": "object",
        "properties": properties,
        "required": required,
        "additionalProperties": False,
    }


def validate_record(entity: declarations.Entity, record: dict[str, Any]) -> list[dict[str, str]]:
    """Contract violations for one import row, empty when it conforms.

    Each violation names the field path and the contract clause in
    plain terms; the caller quarantines the row with these reasons
    attached rather than guessing which field the feed broke.
    """
    validator = Draft202012Validator(schema_for_entity(entity))
    violations: list[dict[str, str]] = []
    for error in sorted(validator.iter_errors(record), key=lambda e: list(e.path)):
        path = ".".join(str(part) for part in error.path) or "(record)"
        violations.append({"field": path, "code": "schema_violation", "message": error.message})
    return violations


def contract_summary(entity: declarations.Entity) -> dict[str, Any]:
    """Operator-facing summary of an entity contract for runbooks."""
    schema = schema_for_entity(entity)
    return {
        "entity": entity.name,
        "required_fields": schema["required"],
        "optional_fields": [field.name for field in entity.fields if not field.required],
        "enum_fields": {
            field.name: list(field.choices) for field in entity.fields if field.kind == "enum"
        },
        "additional_properties": False,
    }
