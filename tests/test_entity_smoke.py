"""One real record of every entity type, created through the engine."""

from solarline.engine import Engine
from tests.conftest import (
    make_battery,
    make_inverter,
    make_panel,
    make_project,
    make_quote,
    make_survey,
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
    ("crew", "crew-a", {"name": "Alpha", "lead_id": "boss", "size": "4", "specialism": "roof"}),
    (
        "assignment",
        "as1",
        {
            "project_id": "pr1",
            "crew_id": "crew-a",
            "starts_on": "2027-02-01",
            "ends_on": "2027-02-05",
            "role": "install",
        },
    ),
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
    (
        "meter_reading",
        "mr1",
        {
            "site_id": "site1",
            "channel": "generation",
            "reading_on": "2027-03-15",
            "energy_wh": "42000",
            "quality": "measured",
        },
    ),
    (
        "fault_ticket",
        "ft1",
        {
            "site_id": "site1",
            "category": "inverter",
            "severity": "major",
            "summary": "Offline",
            "reported_on": "2027-04-01",
            "due_on": "2027-04-03",
            "lost_yield_wh": "1000",
        },
    ),
    (
        "maintenance_plan",
        "mp1",
        {
            "site_id": "site1",
            "kind": "cleaning",
            "interval_days": "180",
            "next_due_on": "2027-09-01",
            "visit_price_cents": "150.00",
        },
    ),
    ("maintenance_visit", "mv1", {"plan_id": "mp1", "scheduled_on": "2027-09-01"}),
    (
        "warranty",
        "w1",
        {
            "site_id": "site1",
            "component": "panel",
            "manufacturer": "Helios",
            "starts_on": "2027-02-12",
            "expires_on": "2052-02-12",
            "cover_limit_cents": "100.00",
        },
    ),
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
    (
        "spare_part",
        "mc4",
        {
            "sku": "MC4-SET",
            "description": "MC4 pair",
            "category": "connector",
            "reorder_level": "5",
            "unit_cost_cents": "3.50",
        },
    ),
    (
        "stock_movement",
        "sm1",
        {"part_id": "mc4", "kind": "receipt", "quantity_delta": "50", "moved_on": "2027-04-02"},
    ),
    (
        "milestone",
        "ms1",
        {
            "project_id": "pr1",
            "label": "Signing",
            "share_bp": "3000",
            "amount_cents": "2700.00",
            "due_on": "2027-02-01",
            "trigger": "signing",
        },
    ),
    (
        "invoice",
        "inv1",
        {
            "customer_id": "acme",
            "number": "INV-001",
            "subtotal_cents": "100.00",
            "tax_bp": "2000",
            "total_cents": "120.00",
            "issued_on": "2027-02-12",
            "due_on": "2027-03-14",
        },
    ),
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
    ("task", "t1", {"title": "Chase", "due_on": "2027-01-15", "priority": "normal"}),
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
    (
        "monitoring_alert",
        "al1",
        {"site_id": "site1", "kind": "offline", "raised_on": "2027-04-01", "lost_yield_wh": "1000"},
    ),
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
    (
        "yield_estimate",
        "ye1",
        {
            "site_id": "site1",
            "survey_id": "sv1",
            "capacity_w": "10000",
            "specific_yield_wh_per_w": "1500",
            "system_loss_bp": "1400",
            "annual_yield_wh": "11610000",
            "confidence_bp": "9000",
        },
    ),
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
    (
        "sla_credit",
        "sla1",
        {
            "contract_id": "sc1",
            "period_start": "2027-03-01",
            "period_end": "2027-03-31",
            "measured_availability_bp": "9750",
            "target_availability_bp": "9900",
            "credit_cents": "60.00",
            "reason": "Inverter outage",
        },
    ),
    (
        "performance_guarantee",
        "pg1",
        {
            "contract_id": "sc1",
            "guaranteed_yield_wh": "11000000",
            "measurement_years": "1",
            "shortfall_rate_bp": "5000",
            "cap_cents": "1000.00",
            "assessed_on": "2028-03-01",
        },
    ),
    (
        "contract_renewal",
        "cr1",
        {
            "contract_id": "sc1",
            "offered_on": "2028-01-15",
            "new_ends_on": "2029-02-28",
            "new_annual_fee_cents": "2520.00",
            "uplift_bp": "500",
        },
    ),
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
    (
        "goods_receipt",
        "gr1",
        {
            "order_id": "po1",
            "received_on": "2027-02-20",
            "received_by_id": "boss",
            "units_received": "50",
            "units_rejected": "0",
        },
    ),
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
        {
            "staff_id": "boss",
            "course": "working_at_height",
            "completed_on": "2027-01-10",
            "expires_on": "2030-01-10",
            "provider": "HeightSafe",
            "passed": "true",
        },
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
        {
            "staff_id": "boss",
            "kind": "harness",
            "issued_on": "2027-01-15",
            "inspection_due_on": "2027-07-15",
            "fit_checked": "true",
        },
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
