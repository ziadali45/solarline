"""Import lineage, quarantine, dataops book and checks."""

from solarline import checks, reports, transfer
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import seed_payload


def _records() -> list[dict[str, object]]:
    good = {
        "id": "newco",
        **seed_payload("customer", email="new@example.com", credit_limit_cents="5000000"),
    }
    bad = {"id": "badco", **seed_payload("customer", email="not-an-email")}
    return [good, bad]


def test_import_records_lineage_and_quarantine(seeded_engine: Engine) -> None:
    result = transfer.import_records(seeded_engine, "customer", _records(), "boss", source="crm")
    assert result["imported"] == ["newco"]
    assert len(result["failures"]) == 1
    run = seeded_engine.show("import_run", result["run_id"], "boss")
    assert run["state"] == "partial"
    assert run["rows_received"] == 2
    assert run["rows_imported"] == 1
    assert run["rows_quarantined"] == 1
    assert run["source"] == "crm"
    quarantined = seeded_engine.list("quarantine_record", "boss")
    assert len(quarantined) == 1
    assert quarantined[0]["record_ref"] == "badco"
    assert quarantined[0]["error_code"] == "schema_violation"


def test_import_all_good_completes(seeded_engine: Engine) -> None:
    records = [
        {
            "id": "solo",
            **seed_payload("customer", email="solo@example.com", credit_limit_cents="5000000"),
        }
    ]
    result = transfer.import_records(seeded_engine, "customer", records, "boss")
    run = seeded_engine.show("import_run", result["run_id"], "boss")
    assert run["state"] == "completed"
    assert seeded_engine.list("quarantine_record", "boss") == []


def test_import_all_bad_fails(seeded_engine: Engine) -> None:
    records = [{"id": "badco", **seed_payload("customer", email="nope")}]
    result = transfer.import_records(seeded_engine, "customer", records, "boss")
    run = seeded_engine.show("import_run", result["run_id"], "boss")
    assert run["state"] == "failed"
    assert run["rows_quarantined"] == 1


def test_dataops_book_and_checks(seeded_engine: Engine, store: Store) -> None:
    transfer.import_records(seeded_engine, "customer", _records(), "boss", source="crm")
    book = reports.run_report(store, seeded_engine.catalog, "dataops", "2027-12-31")
    assert book["quarantine_awaiting_review"] == 1
    assert book["quarantine_by_code"][0]["error_code"] == "schema_violation"
    assert book["recent_runs"][0]["entity_name"] == "customer"
    result = checks.run_checks(store, "2027-12-31")
    by_name = {row["check"]: row for row in result["checks"]}
    assert by_name["import_run_counts_balance"]["status"] == "pass"
    assert by_name["quarantine_without_run"]["status"] == "pass"
