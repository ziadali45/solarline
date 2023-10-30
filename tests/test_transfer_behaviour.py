"""Transfer: export shape, import partial failures, file round-trip."""

import json
import pathlib

import pytest

from solarline import transfer
from solarline.engine import Engine
from solarline.errors import InputError


def test_export_shape_and_count(seeded_engine: Engine) -> None:
    payload = transfer.export_entity(seeded_engine, "customer", "boss")
    assert payload["entity"] == "customer"
    assert payload["count"] == 1
    assert payload["records"][0]["id"] == "acme"
    assert payload["records"][0]["credit_limit_cents"] == 5000000


def test_import_partial_failures_reported(seeded_engine: Engine) -> None:
    records = [
        {
            "id": "globex",
            "name": "Globex",
            "kind": "commercial",
            "email": "ops@globex.example",
            "credit_limit_cents": 100000,
        },
        {
            "id": "bad",
            "name": "Bad",
            "kind": "bogus",
            "email": "b@example.com",
            "credit_limit_cents": 0,
        },
        {
            "id": "initech",
            "name": "Initech",
            "kind": "residential",
            "email": "ops@initech.example",
            "credit_limit_cents": 50000,
        },
    ]
    result = transfer.import_records(seeded_engine, "customer", records, "boss")
    assert result["imported"] == ["globex", "initech"]
    assert len(result["failures"]) == 1
    assert result["failures"][0]["id"] == "bad"
    assert result["failures"][0]["code"] == "schema_violation"
    # Cents round-trip: 100000 cents stays 100000, not 10000000.
    assert seeded_engine.show("customer", "globex", "boss")["credit_limit_cents"] == 100000


def test_import_duplicate_id_fails_row(seeded_engine: Engine) -> None:
    records = [
        {
            "id": "acme",
            "name": "Again",
            "kind": "commercial",
            "email": "again@example.com",
            "credit_limit_cents": 0,
        }
    ]
    result = transfer.import_records(seeded_engine, "customer", records, "boss")
    assert result["imported"] == []
    assert result["failures"][0]["code"] == "duplicate_id"


def test_file_round_trip(seeded_engine: Engine, tmp_path: pathlib.Path) -> None:
    path = tmp_path / "customers.json"
    written = transfer.write_export(seeded_engine, "customer", str(path), "boss")
    assert written["count"] == 1
    payload = json.loads(path.read_text())
    assert payload["records"][0]["id"] == "acme"


def test_read_import_missing_and_bad_json(seeded_engine: Engine, tmp_path: pathlib.Path) -> None:
    with pytest.raises(InputError):
        transfer.read_import(seeded_engine, "customer", str(tmp_path / "no.json"), "boss")
    bad = tmp_path / "bad.json"
    bad.write_text("not json")
    with pytest.raises(InputError):
        transfer.read_import(seeded_engine, "customer", str(bad), "boss")
    shape = tmp_path / "shape.json"
    shape.write_text(json.dumps({"nope": 1}))
    with pytest.raises(InputError):
        transfer.read_import(seeded_engine, "customer", str(shape), "boss")


def test_import_malformed_cents_fails_one_row(seeded_engine: Engine) -> None:
    result = transfer.import_records(
        seeded_engine,
        "invoice",
        [
            {
                "id": "inv-bad",
                "customer_id": "acme",
                "number": "INV-BAD",
                "issued_on": "2027-02-12",
                "due_on": "2027-03-14",
                "subtotal_cents": "not-cents",
                "tax_bp": "0",
                "total_cents": "12000",
            }
        ],
        "boss",
    )
    assert result["imported"] == []
    failures = result["failures"]
    assert isinstance(failures, list) and failures[0]["code"] == "schema_violation"
