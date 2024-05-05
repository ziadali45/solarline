"""Import and export cover round-four entities under the same rules."""

from solarline import transfer
from solarline.engine import Engine
from tests import conftest as makers


def test_export_leads(seeded_engine: Engine) -> None:
    makers.make_lead(seeded_engine)
    payload = transfer.export_entity(seeded_engine, "lead", "boss")
    assert payload["count"] == 1
    records = payload["records"]
    assert isinstance(records, list)
    assert records[0]["contact_name"] == "Lena Lead"


def test_import_campaigns_with_quarantine(seeded_engine: Engine) -> None:
    good = {
        "id": "camp9",
        **makers.seed_payload("campaign"),
        "budget_cents": 500000,
        "spent_cents": 120000,
    }
    bad = {"id": "camp10", **makers.seed_payload("campaign"), "budget_cents": "x", "spent_cents": 0}
    result = transfer.import_records(
        seeded_engine, "campaign", [good, bad], "boss", source="crm-import"
    )
    assert result["imported"] == ["camp9"], result
    failures = result["failures"]
    assert isinstance(failures, list) and len(failures) == 1
    assert seeded_engine.show("campaign", "camp9", "boss")["name"] == "Spring roofs"


def test_export_tariff_plans_empty(seeded_engine: Engine) -> None:
    payload = transfer.export_entity(seeded_engine, "tariff_plan", "boss")
    assert payload["count"] == 0
    assert payload["records"] == []
