"""Round-five records export, import with quarantine, and search."""

from solarline import reports, transfer
from solarline.catalog import build_catalog
from solarline.engine import Engine
from solarline.store import Store
from tests import conftest as makers


def test_export_round5_entities(seeded_engine: Engine) -> None:
    makers.seed_allocated_community(seeded_engine)
    makers.make_charge_point(seeded_engine)
    communities = transfer.export_entity(seeded_engine, "energy_community", "boss")
    assert communities["count"] == 1
    assert communities["records"][0]["name"] == "Riverside Solar Cooperative"
    bills = transfer.export_entity(seeded_engine, "member_bill", "boss")
    assert bills["count"] == 1
    assert bills["records"][0]["amount_cents"] == 10080
    points = transfer.export_entity(seeded_engine, "charge_point", "boss")
    assert points["records"][0]["code"] == "CP-01"


def test_import_charge_points_quarantines_bad_row(seeded_engine: Engine) -> None:
    result = transfer.import_records(
        seeded_engine,
        "charge_point",
        [
            {
                "id": "cp9",
                "site_id": "site1",
                "code": "CP-09",
                "rated_w": 11000,
                "connector": "type2",
                "installed_on": "2027-02-01",
            },
            {
                "id": "cp10",
                "site_id": "missing-site",
                "code": "CP-10",
                "rated_w": 11000,
                "connector": "type2",
                "installed_on": "2027-02-01",
            },
        ],
        "boss",
    )
    assert result["imported"] == ["cp9"]
    assert len(result["failures"]) == 1
    assert result["failures"][0]["id"] == "cp10"
    point = seeded_engine.show("charge_point", "cp9", "boss")
    assert point["rated_w"] == 11000


def test_import_community_member_validates_contract(seeded_engine: Engine) -> None:
    makers.make_energy_community(seeded_engine)
    result = transfer.import_records(
        seeded_engine,
        "community_member",
        [
            {
                "id": "member9",
                "community_id": "comm1",
                "customer_id": "acme",
                "shares": "ten",
                "allocation_bp": 400,
                "joined_on": "2026-07-01",
            }
        ],
        "boss",
    )
    assert result["imported"] == []
    assert result["failures"][0]["code"] == "schema_violation"


def test_search_finds_round5_records(seeded_engine: Engine, store: Store) -> None:
    makers.seed_allocated_community(seeded_engine)
    makers.make_charge_point(seeded_engine)
    catalog = build_catalog()
    hits = reports.search(store, catalog, "Riverside")["hits"]
    assert any(hit["entity"] == "energy_community" for hit in hits)
    hits = reports.search(store, catalog, "CP-01")["hits"]
    assert any(hit["entity"] == "charge_point" for hit in hits)
    assert reports.search(store, catalog, "no-such-thing")["hits"] == []
