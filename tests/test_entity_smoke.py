"""One real record of every entity type, created through the engine."""

from solarline.engine import Engine
from tests.conftest import (
    make_battery,
    make_inverter,
    make_panel,
    make_project,
    make_quote,
    make_survey,
    seed_payload,
)

SAMPLES: list[tuple[str, str, dict[str, str]]] = [
    ("permit", "pm1", seed_payload("permit")),
    ("grid_connection", "gc1", seed_payload("grid_connection")),
    ("crew", "crew-a", seed_payload("crew")),
    ("assignment", "as1", seed_payload("assignment")),
    ("commissioning_test", "ct1", seed_payload("commissioning_test")),
    ("inspection", "in1", seed_payload("inspection")),
    ("telemetry_import", "ti1", seed_payload("telemetry_import")),
    ("meter_reading", "mr1", seed_payload("meter_reading")),
    ("fault_ticket", "ft1", seed_payload("fault_ticket")),
    ("maintenance_plan", "mp1", seed_payload("maintenance_plan")),
    ("maintenance_visit", "mv1", seed_payload("maintenance_visit")),
    ("warranty", "w1", seed_payload("warranty", starts_on="2027-02-12", expires_on="2052-02-12")),
    ("rma", "rma1", seed_payload("rma")),
    ("rma_shipment", "ship1", seed_payload("rma_shipment")),
    ("claim_assessment", "ca1", seed_payload("claim_assessment")),
    ("dispatch_schedule", "ds1", seed_payload("dispatch_schedule")),
    ("dispatch_event", "de1", seed_payload("dispatch_event")),
    ("portal_access", "pa1", seed_payload("portal_access")),
    ("portal_export", "pe1", seed_payload("portal_export")),
    ("cleaning_visit", "cv1", seed_payload("cleaning_visit")),
    ("vegetation_survey", "vs1", seed_payload("vegetation_survey")),
    ("import_run", "run1", seed_payload("import_run")),
    ("quarantine_record", "qr1", seed_payload("quarantine_record")),
    ("lead", "lead1", seed_payload("lead")),
    ("opportunity", "opp1", seed_payload("opportunity")),
    ("sales_activity", "act1", seed_payload("sales_activity")),
    ("campaign", "camp1", seed_payload("campaign")),
    ("spare_part", "mc4", seed_payload("spare_part")),
    ("stock_movement", "sm1", seed_payload("stock_movement")),
    ("milestone", "ms1", seed_payload("milestone")),
    ("invoice", "inv1", seed_payload("invoice")),
    ("payment", "pay1", seed_payload("payment")),
    ("document", "doc1", seed_payload("document")),
    ("task", "t1", seed_payload("task")),
    ("safety_permit", "sp1", seed_payload("safety_permit")),
    ("installed_asset", "asset1", seed_payload("installed_asset")),
    ("asset_component", "comp1", seed_payload("asset_component")),
    ("asset_transfer", "xfer1", seed_payload("asset_transfer")),
    ("asset_retirement", "ret1", seed_payload("asset_retirement")),
    ("asset_valuation", "val1", seed_payload("asset_valuation")),
    ("tariff_plan", "plan1", seed_payload("tariff_plan")),
    ("tariff_period", "per1", seed_payload("tariff_period")),
    ("optimisation_run", "opt1", seed_payload("optimisation_run")),
    ("savings_commitment", "save1", seed_payload("savings_commitment")),
    ("string_layout", "sl1", seed_payload("string_layout")),
    ("monitoring_alert", "al1", seed_payload("monitoring_alert")),
    ("quote_line", "ql1", seed_payload("quote_line")),
    ("yield_estimate", "ye1", seed_payload("yield_estimate")),
    ("service_contract", "sc1", seed_payload("service_contract")),
    ("sla_credit", "sla1", seed_payload("sla_credit", reason="Inverter outage")),
    ("performance_guarantee", "pg1", seed_payload("performance_guarantee")),
    ("contract_renewal", "cr1", seed_payload("contract_renewal", offered_on="2028-01-15")),
    ("supplier", "sup1", seed_payload("supplier")),
    ("purchase_order", "po1", seed_payload("purchase_order")),
    ("purchase_line", "pl1", seed_payload("purchase_line")),
    ("goods_receipt", "gr1", seed_payload("goods_receipt", units_received="50")),
    ("incident_report", "ir1", seed_payload("incident_report")),
    (
        "training_record",
        "tr1",
        seed_payload(
            "training_record",
            course="working_at_height",
            completed_on="2027-01-10",
            expires_on="2030-01-10",
            provider="HeightSafe",
        ),
    ),
    ("toolbox_talk", "tt1", seed_payload("toolbox_talk")),
    ("energy_community", "comm1", seed_payload("energy_community")),
    ("community_member", "member1", seed_payload("community_member")),
    ("allocation_period", "alloc1", seed_payload("allocation_period")),
    ("member_bill", "mbill1", seed_payload("member_bill")),
    ("charge_point", "cp1", seed_payload("charge_point")),
    ("charging_session", "sess1", seed_payload("charging_session")),
    ("roaming_partner", "roam1", seed_payload("roaming_partner")),
    ("charging_tariff", "ctariff1", seed_payload("charging_tariff")),
    (
        "ppe_item",
        "ppe1",
        seed_payload("ppe_item", issued_on="2027-01-15", inspection_due_on="2027-07-15"),
    ),
]


def test_every_entity_creates(seeded_engine: Engine) -> None:
    make_survey(seeded_engine)
    make_panel(seeded_engine)
    make_inverter(seeded_engine)
    make_battery(seeded_engine)
    make_quote(seeded_engine)
    make_project(seeded_engine)
    created = {
        "staff",
        "customer",
        "site",
        "survey",
        "panel_model",
        "inverter_model",
        "battery_model",
        "quote",
        "project",
    }
    for entity_name, record_id, payload in SAMPLES:
        row = seeded_engine.create(entity_name, record_id, payload, "boss")
        assert row["id"] == record_id
        assert row["state"] == seeded_engine.catalog.get(entity_name).initial_state
        created.add(entity_name)
    assert created == set(seeded_engine.catalog.names())
