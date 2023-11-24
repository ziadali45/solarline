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
    (
        "permit",
        "pm1",
        {"site_id": "site1", "kind": "building", "authority": "City", "fee_cents": "10.00"},
    ),
    (
        "grid_connection",
        "gc1",
        {
            "site_id": "site1",
            "network_operator": "GridCo",
            "export_limit_w": "8000",
            "connection_type": "three_phase",
            "connection_fee_cents": "10.00",
        },
    ),
    ("crew", "crew-a", seed_payload("crew")),
    ("assignment", "as1", seed_payload("assignment")),
    (
        "commissioning_test",
        "ct1",
        {
            "project_id": "pr1",
            "tester_id": "boss",
            "kind": "polarity",
            "measured_value": "1",
            "unit": "ok",
            "pass_threshold": "1",
            "tested_on": "2027-02-10",
        },
    ),
    (
        "inspection",
        "in1",
        {
            "site_id": "site1",
            "inspector_id": "boss",
            "kind": "handover",
            "inspected_on": "2027-02-12",
            "soiling_loss_bp": "100",
            "hotspots_found": "0",
        },
    ),
    (
        "telemetry_import",
        "ti1",
        {
            "site_id": "site1",
            "source": "manual",
            "period_start": "2027-03-01",
            "period_end": "2027-03-31",
            "rows_received": "31",
            "rows_accepted": "31",
        },
    ),
    ("meter_reading", "mr1", seed_payload("meter_reading")),
    ("fault_ticket", "ft1", seed_payload("fault_ticket")),
    ("maintenance_plan", "mp1", seed_payload("maintenance_plan")),
    ("maintenance_visit", "mv1", {"plan_id": "mp1", "scheduled_on": "2027-09-01"}),
    ("warranty", "w1", seed_payload("warranty", starts_on="2027-02-12", expires_on="2052-02-12")),
    (
        "rma",
        "rma1",
        {
            "warranty_id": "w1",
            "fault_summary": "Cracked",
            "raised_on": "2027-04-01",
            "claim_value_cents": "100.00",
        },
    ),
    ("rma_shipment", "ship1", seed_payload("rma_shipment")),
    ("claim_assessment", "ca1", seed_payload("claim_assessment")),
    ("dispatch_schedule", "ds1", seed_payload("dispatch_schedule")),
    ("dispatch_event", "de1", seed_payload("dispatch_event")),
    ("portal_access", "pa1", seed_payload("portal_access")),
    ("portal_export", "pe1", seed_payload("portal_export")),
    ("spare_part", "mc4", seed_payload("spare_part")),
    ("stock_movement", "sm1", seed_payload("stock_movement")),
    ("milestone", "ms1", seed_payload("milestone")),
    ("invoice", "inv1", seed_payload("invoice")),
    (
        "payment",
        "pay1",
        {
            "invoice_id": "inv1",
            "amount_cents": "120.00",
            "received_on": "2027-02-20",
            "method": "card",
        },
    ),
    (
        "document",
        "doc1",
        {
            "site_id": "site1",
            "kind": "contract",
            "title": "Contract",
            "storage_ref": "files/contract.pdf",
        },
    ),
    ("task", "t1", seed_payload("task")),
    (
        "safety_permit",
        "sp1",
        {
            "project_id": "pr1",
            "kind": "working_at_height",
            "issued_by_id": "boss",
            "valid_from": "2027-02-01",
            "valid_until": "2027-02-12",
            "risk_assessment_done": "true",
        },
    ),
    (
        "installed_asset",
        "asset1",
        {
            "site_id": "site1",
            "kind": "inverter",
            "capacity_w": "10000",
            "installed_on": "2027-02-12",
        },
    ),
    (
        "string_layout",
        "sl1",
        {
            "site_id": "site1",
            "panel_model_id": "p550",
            "inverter_model_id": "inv10",
            "panels_in_series": "18",
            "parallel_strings": "1",
            "string_voc_mv": "896400",
            "array_w": "9900",
        },
    ),
    ("monitoring_alert", "al1", seed_payload("monitoring_alert")),
    (
        "quote_line",
        "ql1",
        {
            "quote_id": "q1",
            "kind": "panel",
            "description": "Panels",
            "quantity": "19",
            "unit_price_cents": "120.00",
            "line_total_cents": "2280.00",
        },
    ),
    ("yield_estimate", "ye1", seed_payload("yield_estimate")),
    (
        "service_contract",
        "sc1",
        {
            "customer_id": "acme",
            "site_id": "site1",
            "tier": "premium",
            "annual_fee_cents": "2400.00",
            "starts_on": "2027-03-01",
            "ends_on": "2028-02-29",
            "response_hours": "24",
            "availability_target_bp": "9900",
            "included_visits": "2",
            "auto_renew": "true",
        },
    ),
    ("sla_credit", "sla1", seed_payload("sla_credit", reason="Inverter outage")),
    ("performance_guarantee", "pg1", seed_payload("performance_guarantee")),
    ("contract_renewal", "cr1", seed_payload("contract_renewal", offered_on="2028-01-15")),
    (
        "supplier",
        "sup1",
        {
            "name": "Helios Direct",
            "email": "sales@helios.example",
            "lead_time_days": "21",
            "on_time_bp": "9400",
            "category": "modules",
            "credit_limit_cents": "50000.00",
        },
    ),
    (
        "purchase_order",
        "po1",
        {
            "supplier_id": "sup1",
            "number": "PO-1001",
            "ordered_on": "2027-02-01",
            "expected_on": "2027-02-22",
            "subtotal_cents": "2280.00",
            "freight_cents": "90.00",
            "total_cents": "2370.00",
            "terms": "net_30",
        },
    ),
    (
        "purchase_line",
        "pl1",
        {
            "order_id": "po1",
            "part_id": "mc4",
            "description": "MC4 pairs",
            "quantity": "50",
            "unit_price_cents": "3.50",
            "line_total_cents": "175.00",
        },
    ),
    ("goods_receipt", "gr1", seed_payload("goods_receipt", units_received="50")),
    (
        "incident_report",
        "ir1",
        {
            "site_id": "site1",
            "reported_by_id": "boss",
            "occurred_on": "2027-02-03",
            "kind": "near_miss",
            "severity": "minor",
            "summary": "Dropped tool, no injury",
            "lost_days": "0",
        },
    ),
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
    (
        "toolbox_talk",
        "tt1",
        {
            "project_id": "pr1",
            "led_by_id": "boss",
            "held_on": "2027-02-01",
            "topic": "Roof edge protection",
            "attendees": "4",
            "signoff_complete": "true",
        },
    ),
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
