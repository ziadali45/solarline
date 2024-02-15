"""Import data contracts: generated schema, quarantine reasons."""

from solarline import contracts, transfer
from solarline.catalog import build_catalog
from solarline.engine import Engine


def _customer() -> object:
    return build_catalog().get("customer")


def test_schema_generated_from_declaration() -> None:
    schema = contracts.schema_for_entity(_customer())  # type: ignore[arg-type]
    assert schema["additionalProperties"] is False
    assert "id" in schema["required"]
    assert schema["properties"]["kind"]["enum"]


def test_conforming_record_has_no_violations() -> None:
    record = {
        "id": "globex",
        "name": "Globex",
        "kind": "commercial",
        "email": "ops@globex.example",
        "credit_limit_cents": 100000,
    }
    assert contracts.validate_record(_customer(), record) == []  # type: ignore[arg-type]


def test_violations_name_the_field_path() -> None:
    record = {"id": "bad id!", "kind": "bogus", "surprise": 1}
    violations = contracts.validate_record(_customer(), record)  # type: ignore[arg-type]
    fields = {v["field"] for v in violations}
    assert "id" in fields
    assert "kind" in fields
    assert all(v["code"] == "schema_violation" for v in violations)


def test_bp_out_of_band_is_a_violation() -> None:
    invoice = build_catalog().get("invoice")
    record = {
        "id": "inv1",
        "customer_id": "acme",
        "number": "INV-1",
        "subtotal_cents": 10000,
        "tax_bp": 20000,
        "total_cents": 12000,
        "issued_on": "2027-02-12",
        "due_on": "2027-03-14",
    }
    violations = contracts.validate_record(invoice, record)
    assert [v["field"] for v in violations] == ["tax_bp"]


def test_import_quarantines_contract_breakers(seeded_engine: Engine) -> None:
    records = [
        {
            "id": "good",
            "name": "Good",
            "kind": "residential",
            "email": "g@example.com",
            "credit_limit_cents": 0,
        },
        {"id": "bad", "name": "Bad", "kind": "bogus", "email": "b@example.com"},
    ]
    result = transfer.import_records(seeded_engine, "customer", records, "boss")
    assert result["imported"] == ["good"]
    failure = result["failures"][0]
    assert failure["code"] == "schema_violation"
    assert failure["violations"]


def test_contract_summary_lists_enums() -> None:
    summary = contracts.contract_summary(_customer())  # type: ignore[arg-type]
    assert summary["entity"] == "customer"
    assert "commercial" in summary["enum_fields"]["kind"]
