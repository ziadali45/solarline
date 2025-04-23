"""Shared fixtures: fresh migrated store, engine and CLI runner."""

from __future__ import annotations

import json
from collections.abc import Callable, Iterator
from pathlib import Path

import pytest

from solarline import schema
from solarline.catalog import build_catalog
from solarline.cli import main
from solarline.engine import Engine
from solarline.store import Store


@pytest.fixture()
def store(tmp_path: Path) -> Iterator[Store]:
    instance = Store(tmp_path / "test.db")
    schema.migrate(instance)
    yield instance
    instance.close()


@pytest.fixture()
def engine(store: Store) -> Engine:
    return Engine(store, build_catalog())


@pytest.fixture()
def db_path(tmp_path: Path) -> str:
    return str(tmp_path / "cli.db")


@pytest.fixture()
def run_cli(
    db_path: str, capsys: pytest.CaptureFixture[str]
) -> Callable[..., tuple[int, str, str]]:
    def run(*argv: str, actor: str | None = "boss") -> tuple[int, str, str]:
        args = ["--db", db_path]
        if actor is not None:
            args += ["--actor", actor]
        code = main([*args, *argv])
        captured = capsys.readouterr()
        return code, captured.out, captured.err

    return run


def as_json(text: str) -> object:
    return json.loads(text)


def seed_site(engine: Engine, actor: str = "boss") -> None:
    """Admin, customer and site: the base most area tests stand on."""
    make_admin(engine, actor)
    _seed_maker("customer")(engine, actor=actor)
    _seed_maker("site")(engine, actor=actor)


def create(
    engine: Engine, entity: str, record_id: str, actor: str = "boss", **payload: str
) -> dict[str, object]:
    """Create a record with keyword payload; actor defaults to boss."""
    return engine.create(entity, record_id, payload, actor)  # type: ignore[return-value]


@pytest.fixture()
def seeded_engine(engine: Engine) -> Engine:
    """Engine with admin, customer and site already registered."""
    seed_site(engine)
    return engine


RunCli = Callable[..., tuple[int, str, str]]


def cli_staff(run_cli: RunCli, staff_id: str, name: str, role: str) -> None:
    """Create one staff record through the CLI and require success."""
    code, _, err = run_cli(
        "staff",
        "create",
        staff_id,
        "--full-name",
        name,
        "--role",
        role,
        "--email",
        f"{staff_id}@example.com",
    )
    assert code == 0, err


def cli_create_attempt(
    run_cli: RunCli, entity: str, record_id: str, actor: str | None = "boss", **over: str
) -> tuple[int, str, str]:
    """Attempt creating the standard seed record through the CLI."""
    payload = {**SEED_DEFAULTS[entity], **over}
    argv = [entity, "create", record_id]
    for field, value in payload.items():
        argv += ["--" + field.replace("_", "-"), value.replace("{id}", record_id)]
    return run_cli(*argv, actor=actor)


def cli_customer_attempt(
    run_cli: RunCli, credit: str = "0", actor: str | None = "boss", email: str = "a@acme.example"
) -> tuple[int, str, str]:
    """Attempt the standard Acme customer creation, returning the answer."""
    return cli_create_attempt(
        run_cli, "customer", "acme", actor=actor, email=email, credit_limit_cents=credit
    )


def cli_customer(run_cli: RunCli, email: str = "a@acme.example", credit: str = "0") -> None:
    """Create the standard Acme customer through the CLI."""
    code, _, err = cli_customer_attempt(run_cli, credit=credit, email=email)
    assert code == 0, err


def cli_site(run_cli: RunCli, site_id: str = "site1") -> None:
    """Create the standard ground-mount site through the CLI."""
    code, _, err = run_cli(
        "site",
        "create",
        site_id,
        "--customer-id",
        "acme",
        "--address",
        "1 Solar Way",
        "--latitude-microdeg",
        "30044000",
        "--longitude-microdeg",
        "31235700",
        "--mounting",
        "ground",
        "--usable-area-m2",
        "40000",
        "--grid-region",
        "north",
    )
    assert code == 0, err


def bootstrap_cli(run_cli: RunCli, credit: str = "50000.00") -> None:
    """Admin plus Acme customer: the base most CLI tests stand on."""
    cli_staff(run_cli, "boss", "Boss", "admin")
    cli_customer(run_cli, email="ops@acme.example", credit=credit)


def seed_cli(run_cli: RunCli, credit: str = "0") -> None:
    """Init, admin, viewer and Acme customer for seat-sensitive tests."""
    assert run_cli("init")[0] == 0
    cli_staff(run_cli, "boss", "Boss", "admin")
    cli_staff(run_cli, "vic", "Vic", "viewer")
    cli_customer(run_cli, credit=credit)


def _make(
    engine: Engine,
    entity: str,
    record_id: str,
    defaults: dict[str, str],
    over: dict[str, str],
    actor: str = "boss",
) -> dict[str, object]:
    payload = {
        key: value.replace("{actor}", actor).replace("{id}", record_id)
        for key, value in {**defaults, **over}.items()
    }
    return create(engine, entity, record_id, actor=actor, **payload)


SEED_DEFAULTS: dict[str, dict[str, str]] = {
    "warranty": {
        "site_id": "site1",
        "component": "panel",
        "manufacturer": "Helios",
        "starts_on": "2020-01-01",
        "expires_on": "2025-01-01",
        "cover_limit_cents": "100.00",
    },
    "invoice": {
        "customer_id": "acme",
        "number": "INV-001",
        "subtotal_cents": "100.00",
        "tax_bp": "2000",
        "total_cents": "120.00",
        "issued_on": "2027-02-12",
        "due_on": "2027-03-14",
    },
    "milestone": {
        "project_id": "pr1",
        "label": "Signing",
        "share_bp": "3000",
        "amount_cents": "2700.00",
        "due_on": "2027-02-01",
        "trigger": "signing",
    },
    "spare_part": {
        "sku": "MC4-SET",
        "description": "MC4 pair",
        "category": "connector",
        "reorder_level": "5",
        "unit_cost_cents": "3.50",
    },
    "stock_movement": {
        "part_id": "mc4",
        "kind": "receipt",
        "quantity_delta": "50",
        "moved_on": "2027-04-02",
    },
    "meter_reading": {
        "site_id": "site1",
        "channel": "generation",
        "reading_on": "2027-03-15",
        "energy_wh": "42000",
        "quality": "measured",
    },
    "yield_estimate": {
        "site_id": "site1",
        "survey_id": "sv1",
        "capacity_w": "10000",
        "specific_yield_wh_per_w": "1500",
        "system_loss_bp": "1400",
        "annual_yield_wh": "11610000",
        "confidence_bp": "9000",
    },
    "maintenance_plan": {
        "site_id": "site1",
        "kind": "cleaning",
        "interval_days": "180",
        "next_due_on": "2027-09-01",
        "visit_price_cents": "150.00",
    },
    "fault_ticket": {
        "site_id": "site1",
        "category": "inverter",
        "severity": "major",
        "summary": "Offline",
        "reported_on": "2027-04-01",
        "due_on": "2027-04-03",
        "lost_yield_wh": "1000",
    },
    "task": {
        "title": "Chase",
        "due_on": "2027-01-15",
        "priority": "normal",
    },
    "monitoring_alert": {
        "site_id": "site1",
        "kind": "offline",
        "raised_on": "2027-04-01",
        "lost_yield_wh": "1000",
    },
    "training_record": {
        "staff_id": "boss",
        "course": "first_aid",
        "completed_on": "2026-03-01",
        "expires_on": "2027-03-01",
        "provider": "MedSafe",
        "passed": "true",
    },
    "sla_credit": {
        "contract_id": "sc1",
        "period_start": "2027-03-01",
        "period_end": "2027-03-31",
        "measured_availability_bp": "9750",
        "target_availability_bp": "9900",
        "credit_cents": "60.00",
        "reason": "Outage",
    },
    "incident_report": {
        "reported_by_id": "boss",
        "occurred_on": "2027-02-03",
        "kind": "near_miss",
        "severity": "minor",
        "summary": "Dropped tool",
        "lost_days": "0",
    },
    "ppe_item": {
        "staff_id": "boss",
        "kind": "harness",
        "issued_on": "2026-07-15",
        "inspection_due_on": "2027-01-15",
        "fit_checked": "true",
    },
    "assignment": {
        "project_id": "pr1",
        "crew_id": "crew-a",
        "starts_on": "2027-02-01",
        "ends_on": "2027-02-05",
        "role": "install",
    },
    "crew": {
        "name": "Alpha",
        "lead_id": "boss",
        "size": "4",
        "specialism": "roof",
    },
    "contract_renewal": {
        "contract_id": "sc1",
        "offered_on": "2027-06-01",
        "new_ends_on": "2029-02-28",
        "new_annual_fee_cents": "2520.00",
        "uplift_bp": "500",
    },
    "performance_guarantee": {
        "contract_id": "sc1",
        "guaranteed_yield_wh": "11000000",
        "measurement_years": "1",
        "shortfall_rate_bp": "5000",
        "cap_cents": "1000.00",
        "assessed_on": "2028-03-01",
    },
    "rma_shipment": {
        "rma_id": "rma1",
        "direction": "outbound",
        "carrier": "FastFreight",
        "tracking_reference": "FF-100",
        "shipped_on": "2027-04-05",
        "expected_on": "2027-04-09",
        "freight_cents": "45.00",
        "units": "1",
    },
    "claim_assessment": {
        "warranty_id": "w1",
        "rma_id": "rma1",
        "assessor_id": "boss",
        "assessed_on": "2027-04-03",
        "decision": "covered",
        "assessed_value_cents": "100.00",
        "deductible_cents": "0.00",
        "rationale": "Manufacturing defect confirmed",
    },
    "dispatch_schedule": {
        "site_id": "site1",
        "battery_model_id": "bat10",
        "valid_from": "2027-04-01",
        "valid_until": "2027-09-30",
        "strategy": "peak_shaving",
        "charge_window_start_minute": "600",
        "discharge_window_start_minute": "1020",
        "reserve_floor_bp": "2000",
        "max_cycles_per_day": "1",
    },
    "dispatch_event": {
        "schedule_id": "ds1",
        "event_on": "2027-04-02",
        "direction": "discharge",
        "energy_wh": "8000",
        "peak_power_w": "5000",
        "starting_soc_bp": "9000",
        "ending_soc_bp": "2000",
        "revenue_cents": "12.00",
        "trigger": "evening_peak",
    },
    "portal_access": {
        "customer_id": "acme",
        "contact_email": "ops@acme.example",
        "scope": "full",
        "granted_on": "2027-04-01",
        "expires_on": "2028-04-01",
        "mfa_enrolled": "true",
    },
    "portal_export": {
        "customer_id": "acme",
        "site_id": "site1",
        "kind": "generation",
        "period_start": "2027-03-01",
        "period_end": "2027-03-31",
        "row_count": "31",
        "checksum": "sha256:abc123",
        "generated_on": "2027-04-02",
    },
    "goods_receipt": {
        "order_id": "po1",
        "received_on": "2027-02-20",
        "received_by_id": "boss",
        "units_received": "10",
        "units_rejected": "0",
    },
    "permit": {
        "site_id": "site1",
        "kind": "building",
        "authority": "City",
        "fee_cents": "10.00",
    },
    "grid_connection": {
        "site_id": "site1",
        "network_operator": "GridCo",
        "export_limit_w": "8000",
        "connection_type": "three_phase",
        "connection_fee_cents": "10.00",
    },
    "commissioning_test": {
        "project_id": "pr1",
        "tester_id": "boss",
        "kind": "polarity",
        "measured_value": "1",
        "unit": "ok",
        "pass_threshold": "1",
        "tested_on": "2027-02-10",
    },
    "inspection": {
        "site_id": "site1",
        "inspector_id": "boss",
        "kind": "handover",
        "inspected_on": "2027-02-12",
        "soiling_loss_bp": "100",
        "hotspots_found": "0",
    },
    "telemetry_import": {
        "site_id": "site1",
        "source": "manual",
        "period_start": "2027-03-01",
        "period_end": "2027-03-31",
        "rows_received": "31",
        "rows_accepted": "31",
    },
    "maintenance_visit": {
        "plan_id": "mp1",
        "scheduled_on": "2027-09-01",
    },
    "rma": {
        "warranty_id": "w1",
        "fault_summary": "Cracked",
        "raised_on": "2027-04-01",
        "claim_value_cents": "100.00",
    },
    "payment": {
        "invoice_id": "inv1",
        "amount_cents": "120.00",
        "received_on": "2027-02-20",
        "method": "card",
    },
    "document": {
        "site_id": "site1",
        "kind": "contract",
        "title": "Contract",
        "storage_ref": "files/contract.pdf",
    },
    "safety_permit": {
        "project_id": "pr1",
        "kind": "working_at_height",
        "issued_by_id": "boss",
        "valid_from": "2027-02-01",
        "valid_until": "2027-02-12",
        "risk_assessment_done": "true",
    },
    "installed_asset": {
        "site_id": "site1",
        "kind": "inverter",
        "capacity_w": "10000",
        "installed_on": "2027-02-12",
    },
    "string_layout": {
        "site_id": "site1",
        "panel_model_id": "p550",
        "inverter_model_id": "inv10",
        "panels_in_series": "18",
        "parallel_strings": "1",
        "string_voc_mv": "896400",
        "array_w": "9900",
    },
    "quote_line": {
        "quote_id": "q1",
        "kind": "panel",
        "description": "Panels",
        "quantity": "19",
        "unit_price_cents": "120.00",
        "line_total_cents": "2280.00",
    },
    "service_contract": {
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
    "supplier": {
        "name": "Helios Direct",
        "email": "sales@helios.example",
        "lead_time_days": "21",
        "on_time_bp": "9400",
        "category": "modules",
        "credit_limit_cents": "50000.00",
    },
    "purchase_order": {
        "supplier_id": "sup1",
        "number": "PO-1001",
        "ordered_on": "2027-02-01",
        "expected_on": "2027-02-22",
        "subtotal_cents": "2280.00",
        "freight_cents": "90.00",
        "total_cents": "2370.00",
        "terms": "net_30",
    },
    "purchase_line": {
        "order_id": "po1",
        "description": "MC4 pairs",
        "quantity": "50",
        "unit_price_cents": "3.50",
        "line_total_cents": "175.00",
    },
    "toolbox_talk": {
        "led_by_id": "boss",
        "held_on": "2027-02-01",
        "topic": "Roof edge protection",
        "attendees": "4",
        "signoff_complete": "true",
    },
    "staff": {
        "full_name": "Boss",
        "role": "admin",
        "email": "{id}@example.com",
    },
    "customer": {
        "name": "Acme",
        "kind": "commercial",
        "email": "{id}@example.com",
        "credit_limit_cents": "50000.00",
    },
    "site": {
        "customer_id": "acme",
        "address": "1 Solar Way",
        "latitude_microdeg": "30044000",
        "longitude_microdeg": "31235700",
        "mounting": "roof",
        "usable_area_m2": "400",
        "grid_region": "north",
    },
    "survey": {
        "site_id": "site1",
        "surveyor_id": "{actor}",
        "surveyed_on": "2026-12-20",
        "roof_pitch_deg": "30",
        "azimuth_deg": "180",
        "shading_loss_bp": "1000",
        "structure": "sound",
    },
    "panel_model": {
        "manufacturer": "Helios",
        "model_code": "H-550",
        "watt_peak": "550",
        "area_cm2": "22700",
        "efficiency_bp": "2130",
        "voc_mv": "49800",
        "isc_ma": "13900",
        "unit_price_cents": "120.00",
        "warranty_years": "25",
    },
    "inverter_model": {
        "manufacturer": "Voltwerk",
        "model_code": "V-10K",
        "rated_w": "10000",
        "max_dc_v": "1000",
        "mppt_count": "3",
        "peak_efficiency_bp": "9780",
        "phase": "three",
        "unit_price_cents": "1800.00",
        "warranty_years": "10",
    },
    "battery_model": {
        "manufacturer": "Storecell",
        "model_code": "S-10",
        "capacity_wh": "10240",
        "max_discharge_w": "5000",
        "depth_of_discharge_bp": "9000",
        "cycle_life": "6000",
        "chemistry": "lfp",
        "unit_price_cents": "3200.00",
        "warranty_years": "10",
    },
    "quote": {
        "customer_id": "acme",
        "site_id": "site1",
        "capacity_w": "10000",
        "subtotal_cents": "10000.00",
        "discount_bp": "1000",
        "tax_bp": "2000",
        "total_cents": "10800.00",
        "valid_until": "2027-01-31",
        "finance": "cash",
    },
    "project": {
        "site_id": "site1",
        "manager_id": "{actor}",
        "capacity_w": "10000",
        "planned_start": "2027-02-01",
        "planned_finish": "2027-02-12",
        "budget_cents": "9000.00",
        "progress_bp": "0",
    },
    "cleaning_visit": {
        "site_id": "site1",
        "scheduled_on": "2027-05-01",
        "method": "water",
        "water_litres": "800",
        "soiling_before_bp": "600",
        "cost_cents": "180.00",
    },
    "vegetation_survey": {
        "site_id": "site1",
        "surveyor_id": "boss",
        "surveyed_on": "2027-05-02",
        "max_height_mm": "4200",
        "shading_loss_bp": "350",
        "action": "trim",
        "next_survey_on": "2027-11-02",
    },
    "import_run": {
        "entity_name": "customer",
        "source": "crm-export",
        "started_on": "2027-05-03",
        "rows_received": "10",
        "rows_imported": "9",
        "rows_quarantined": "1",
    },
    "lead": {
        "customer_id": "acme",
        "contact_name": "Lena Lead",
        "email": "lena@example.com",
        "source": "referral",
        "estimated_capacity_w": "8000",
        "score_bp": "7000",
        "owner_id": "boss",
        "received_on": "2027-01-05",
        "next_action_on": "2027-01-12",
    },
    "opportunity": {
        "lead_id": "lead1",
        "customer_id": "acme",
        "owner_id": "boss",
        "value_cents": "24000.00",
        "probability_bp": "6000",
        "capacity_w": "8000",
        "expected_close_on": "2027-03-01",
    },
    "sales_activity": {
        "opportunity_id": "opp1",
        "lead_id": "lead1",
        "owner_id": "boss",
        "kind": "call",
        "due_on": "2027-01-20",
    },
    "campaign": {
        "name": "Spring roofs",
        "channel": "search",
        "budget_cents": "5000.00",
        "spent_cents": "1200.00",
        "target_leads": "40",
        "starts_on": "2027-01-01",
        "ends_on": "2027-03-31",
    },
    "asset_component": {
        "asset_id": "asset1",
        "kind": "fan",
        "installed_on": "2027-02-12",
        "expected_life_days": "1825",
        "replacement_cost_cents": "250.00",
    },
    "asset_transfer": {
        "asset_id": "asset1",
        "from_site_id": "site1",
        "to_site_id": "site1",
        "moved_on": "2027-05-01",
        "reason": "repair",
        "transport_cost_cents": "80.00",
    },
    "asset_retirement": {
        "asset_id": "asset1",
        "retired_on": "2032-02-12",
        "method": "recycled",
        "residual_value_cents": "300.00",
        "disposal_cost_cents": "120.00",
    },
    "asset_valuation": {
        "asset_id": "asset1",
        "valuer_id": "boss",
        "valued_on": "2027-06-01",
        "book_value_cents": "9000.00",
        "market_value_cents": "8500.00",
        "basis": "market",
    },
    "tariff_plan": {
        "customer_id": "acme",
        "supplier_name": "GridCo",
        "plan_code": "TOU-2027",
        "standing_charge_cents_per_day": "0.45",
        "export_price_cents_per_kwh": "0.08",
        "valid_from": "2027-01-01",
        "valid_until": "2027-12-31",
    },
    "tariff_period": {
        "plan_id": "plan1",
        "window": "peak",
        "starts_minute": "1020",
        "ends_minute": "1260",
        "import_price_cents_per_kwh": "0.42",
    },
    "optimisation_run": {
        "site_id": "site1",
        "plan_id": "plan1",
        "strategy": "load_shift",
        "period_start": "2027-02-01",
        "period_end": "2027-02-28",
        "baseline_cost_cents": "18000",
        "optimised_cost_cents": "15000",
        "shifted_wh": "120000",
    },
    "savings_commitment": {
        "run_id": "opt1",
        "customer_id": "acme",
        "committed_saving_cents": "25.00",
        "confidence_bp": "8000",
        "committed_on": "2027-03-01",
    },
    "quarantine_record": {
        "run_id": "run1",
        "entity_name": "customer",
        "record_ref": "bad1",
        "error_code": "schema_violation",
        "detail": "email: not an email",
    },
    "energy_community": {
        "name": "Riverside Solar Cooperative",
        "region": "south",
        "legal_form": "cooperative",
        "capacity_w": "250000",
        "share_price_cents": "250.00",
        "founded_on": "2026-06-01",
    },
    "community_member": {
        "community_id": "comm1",
        "customer_id": "acme",
        "shares": "10",
        "allocation_bp": "400",
        "joined_on": "2026-07-01",
    },
    "allocation_period": {
        "community_id": "comm1",
        "period_start": "2027-03-01",
        "period_end": "2027-03-31",
        "generated_wh": "18000000",
        "allocated_wh": "17100000",
        "price_cents_per_kwh": "0.14",
    },
    "member_bill": {
        "member_id": "member1",
        "period_id": "alloc1",
        "energy_wh": "684000",
        "amount_cents": "95.76",
        "issued_on": "2027-04-05",
        "due_on": "2027-04-19",
    },
    "charge_point": {
        "site_id": "site1",
        "code": "CP-01",
        "rated_w": "22000",
        "connector": "type2",
        "installed_on": "2027-01-15",
    },
    "charging_session": {
        "charge_point_id": "cp1",
        "customer_id": "acme",
        "started_on": "2027-03-10",
        "energy_wh": "38500",
        "idle_minutes": "12",
        "amount_cents": "17.33",
    },
    "roaming_partner": {
        "name": "EuroCharge",
        "country_code": "DE",
        "fee_bp": "800",
        "joined_on": "2026-09-01",
    },
    "charging_tariff": {
        "partner_id": "roam1",
        "name": "Standard 2027",
        "price_cents_per_kwh": "0.45",
        "idle_fee_cents_per_hour": "6.00",
        "valid_from": "2027-01-01",
        "valid_until": "2027-12-31",
    },
    "land_lease": {
        "site_id": "site1",
        "landlord": "Hartley Estates",
        "parcel_ref": "HE-114",
        "annual_rent_cents": "12000.00",
        "indexation_bp": "250",
        "starts_on": "2027-01-01",
        "ends_on": "2052-01-01",
        "break_on": "2042-01-01",
    },
    "easement": {
        "site_id": "site1",
        "beneficiary": "GridCo",
        "kind": "cable",
        "width_mm": "3000",
        "granted_on": "2027-02-01",
    },
    "rent_review": {
        "lease_id": "lease1",
        "review_on": "2032-01-01",
        "current_rent_cents": "12000.00",
        "proposed_rent_cents": "13200.00",
    },
    "reinstatement_bond": {
        "site_id": "site1",
        "provider": "Surety Mutual",
        "amount_cents": "250000.00",
        "issued_on": "2027-01-15",
        "expires_on": "2052-06-01",
    },
    "insurance_policy": {
        "site_id": "site1",
        "insurer": "Helios Mutual",
        "policy_number": "HM-2027-114",
        "cover_kind": "property",
        "sum_insured_cents": "5000000.00",
        "deductible_cents": "25000.00",
        "premium_cents": "42000.00",
        "starts_on": "2027-01-01",
        "ends_on": "2028-01-01",
    },
    "policy_endorsement": {
        "policy_id": "pol1",
        "kind": "limit_change",
        "effective_on": "2027-07-01",
        "premium_delta_cents": "1500.00",
        "new_sum_insured_cents": "5500000.00",
        "summary": "Battery extension added",
    },
    "claim_notice": {
        "policy_id": "pol1",
        "incident_on": "2027-03-14",
        "notified_on": "2027-03-16",
        "reserve_cents": "180000.00",
        "description": "Storm damage to tracker row",
    },
    "claim_payment": {
        "claim_id": "claim1",
        "kind": "interim",
        "amount_cents": "60000.00",
    },
    "firmware_release": {
        "device_kind": "inverter",
        "version": "4.2.1",
        "released_on": "2027-03-01",
        "checksum": "9f2ac41bd807e6a5",
        "critical": "true",
    },
    "patch_campaign": {
        "release_id": "fw1",
        "site_id": "site1",
        "scheduled_on": "2027-03-10",
        "window_minutes": "120",
        "devices_total": "40",
        "devices_patched": "0",
    },
    "access_review": {
        "system": "portal",
        "reviewer_id": "boss",
        "due_on": "2027-04-01",
        "accounts_reviewed": "0",
        "accounts_revoked": "0",
    },
    "vendor_risk_assessment": {
        "supplier_id": "sup1",
        "assessed_on": "2027-02-01",
        "score_bp": "8200",
        "tier": "low",
        "next_due_on": "2028-02-01",
    },
    "subcontractor": {
        "name": "BrightSpark Electrical",
        "trade": "electrical",
        "contact_email": "ops@brightspark.example",
        "insurance_expires_on": "2027-12-31",
        "day_rate_cents": "450.00",
    },
    "timesheet": {
        "staff_id": "boss",
        "week_starting": "2027-03-08",
        "minutes_worked": "2400",
        "overtime_minutes": "180",
    },
    "expense_claim": {
        "staff_id": "boss",
        "category": "fuel",
        "amount_cents": "86.40",
        "incurred_on": "2027-03-09",
        "receipt_ref": "RCPT-114",
    },
    "vehicle": {
        "registration": "SL27 VAN",
        "kind": "van",
        "odometer_km": "48200",
        "mot_due_on": "2027-11-01",
        "insured_until": "2027-12-01",
    },
    "calibration_certificate": {
        "instrument": "Torque wrench",
        "serial": "TW-2214",
        "calibrated_on": "2027-02-01",
        "due_on": "2028-02-01",
        "lab": "Metrology Ltd",
        "result": "pass",
    },
    "lab_test": {
        "site_id": "site1",
        "sample_ref": "SOIL-01",
        "test_kind": "soil_resistivity",
        "tested_on": "2027-02-10",
        "measured_value": "84",
        "unit": "ohm_m",
        "verdict": "pass",
    },
    "structural_assessment": {
        "site_id": "site1",
        "structure_kind": "roof",
        "assessed_on": "2027-02-12",
        "design_load_pa": "1450",
        "reserve_bp": "1800",
        "verdict": "pass",
    },
    "tool_asset": {
        "name": "Torque wrench",
        "serial": "TW-2214",
        "category": "torque",
        "calibration_due_on": "2028-02-01",
        "location": "store",
    },
    "habitat_survey": {
        "site_id": "site1",
        "surveyed_on": "2027-04-15",
        "habitat_kind": "grassland",
        "condition_bp": "6200",
        "species_count": "47",
    },
    "biodiversity_action": {
        "site_id": "site1",
        "action_kind": "planting",
        "due_on": "2027-10-01",
        "area_m2": "8500",
    },
    "noise_assessment": {
        "site_id": "site1",
        "assessed_on": "2027-04-20",
        "receptor": "Mill Cottage",
        "measured_db_x10": "372",
        "limit_db_x10": "400",
        "verdict": "pass",
    },
    "glare_assessment": {
        "site_id": "site1",
        "assessed_on": "2027-04-22",
        "receptor_kind": "road",
        "minutes_per_year": "35",
        "verdict": "marginal",
    },
    "decommissioning_plan": {
        "site_id": "site1",
        "planned_start_on": "2047-03-01",
        "restoration_due_on": "2047-09-01",
        "panel_count": "4200",
        "estimated_mass_kg": "92400",
        "estimated_cost_cents": "185000.00",
    },
    "recycling_batch": {
        "site_id": "site1",
        "material": "module",
        "mass_in_kg": "12000",
        "mass_recovered_kg": "10800",
        "processor": "PanelCycle Ltd",
        "sent_on": "2027-05-10",
    },
    "waste_transfer_note": {
        "site_id": "site1",
        "note_ref": "WTN-2047-001",
        "carrier": "GreenHaul",
        "destination": "PanelCycle Ltd",
        "mass_kg": "12000",
        "collected_on": "2027-05-10",
    },
    "material_recovery_record": {
        "site_id": "site1",
        "material": "aluminium",
        "mass_kg": "3400",
        "proceeds_cents": "6120.00",
        "sold_on": "2027-05-20",
        "buyer": "MetalWorks",
    },
    "audit_programme": {
        "standard": "ISO 9001",
        "year": "2027",
        "auditor": "CertAssure",
        "planned_on": "2027-06-14",
    },
    "audit_finding": {
        "programme_id": "aud1",
        "severity": "minor",
        "clause": "7.1.5",
        "summary": "Calibration register incomplete",
        "raised_on": "2027-06-15",
        "due_on": "2027-09-15",
    },
    "corrective_action": {
        "finding_id": "find1",
        "owner": "boss",
        "action": "Complete calibration register",
        "due_on": "2027-08-31",
    },
    "compliance_obligation": {
        "title": "Environmental permit annual return",
        "source": "permit",
        "owner": "boss",
        "review_on": "2027-12-01",
        "review_interval_days": "365",
    },
    "drone_flight": {
        "site_id": "site1",
        "pilot": "boss",
        "airframe_serial": "UAV-009",
        "flown_on": "2027-07-10",
        "duration_minutes": "95",
        "wind_ms_x10": "42",
    },
    "thermography_survey": {
        "site_id": "site1",
        "flight_id": "flight1",
        "surveyed_on": "2027-07-10",
        "coverage_bp": "9850",
        "modules_scanned": "4200",
        "hot_spots": "17",
    },
    "defect_finding": {
        "survey_id": "therm1",
        "defect_kind": "hot_spot",
        "severity": "major",
        "module_count": "17",
        "location_ref": "Block C row 12",
    },
    "imagery_delivery": {
        "survey_id": "therm1",
        "recipient": "acme",
        "delivered_on": "2027-07-15",
        "file_count": "1840",
        "checksum": "sha256:9f2c41aa07bd",
    },
    "obsolescence_notice": {
        "part_ref": "INV-50K-G2",
        "manufacturer": "VoltEdge",
        "notice_on": "2027-08-01",
        "last_order_on": "2027-11-30",
        "severity": "major",
    },
    "last_time_buy": {
        "notice_id": "obs1",
        "quantity": "14",
        "unit_cost_cents": "3200.00",
        "order_by_on": "2027-11-15",
        "cover_years": "12",
    },
    "spare_forecast": {
        "part_ref": "INV-50K-G2",
        "installed_base": "240",
        "annual_failure_bp": "180",
        "stock_on_hand": "9",
        "horizon_years": "15",
    },
    "supersession": {
        "old_part_ref": "INV-50K-G2",
        "new_part_ref": "INV-60K-G3",
        "compatibility": "adapter",
        "effective_on": "2028-01-01",
        "notes": "Mounting adapter and firmware profile required",
    },
    "access_track": {
        "site_id": "site1",
        "name": "Main access",
        "length_m": "850",
        "load_rating_kg": "44000",
        "surface": "stone",
        "inspected_on": "2027-09-01",
    },
    "laydown_area": {
        "site_id": "site1",
        "name": "North compound",
        "capacity_m2": "6000",
        "used_m2": "2400",
        "available_from": "2027-09-01",
        "available_until": "2028-03-31",
    },
    "traffic_management_plan": {
        "site_id": "site1",
        "max_movements_per_day": "24",
        "max_vehicle_kg": "44000",
        "route_ref": "TMP-01",
        "approved_on": "2027-08-15",
    },
    "delivery_booking": {
        "site_id": "site1",
        "supplier": "PanelWorks",
        "booked_on": "2027-09-10",
        "vehicle_kg": "32000",
        "load_ref": "MOD-114",
    },
    "abnormal_load": {
        "site_id": "site1",
        "load_ref": "TX-01",
        "mass_kg": "68000",
        "length_m": "18",
        "movement_on": "2027-09-20",
        "escort_ref": "ESC-7",
    },
    "flood_risk_assessment": {
        "site_id": "site1",
        "assessed_on": "2027-10-05",
        "design_event_years": "100",
        "peak_depth_mm": "180",
        "verdict": "marginal",
    },
    "drainage_plan": {
        "site_id": "site1",
        "impermeable_area_m2": "42000",
        "design_rainfall_mm": "65",
        "attenuation_m3": "2900",
        "discharge_limit_lps": "85",
    },
    "watercourse_consent": {
        "site_id": "site1",
        "watercourse": "Mill Brook",
        "consent_ref": "WC-2027-114",
        "granted_on": "2027-09-15",
        "expires_on": "2032-09-14",
    },
    "silt_control": {
        "site_id": "site1",
        "kind": "silt_fence",
        "location_ref": "South boundary",
        "installed_on": "2027-09-20",
        "inspection_due_on": "2027-10-20",
    },
    "water_quality_sample": {
        "site_id": "site1",
        "sampled_on": "2027-10-10",
        "turbidity_ntu_x10": "142",
        "ph_x100": "730",
        "verdict": "pass",
    },
    "curtailment_instruction": {
        "site_id": "site1",
        "instruction_ref": "CUR-2027-081",
        "starts_on": "2027-11-05",
        "ends_on": "2027-11-06",
        "export_cap_w": "2000000",
        "reason": "network_constraint",
    },
    "flexibility_offer": {
        "site_id": "site1",
        "market": "local_flex",
        "delivery_on": "2027-11-12",
        "capacity_w": "1500000",
        "price_cents_per_mwh": "145.00",
        "duration_minutes": "120",
    },
    "balancing_action": {
        "site_id": "site1",
        "action_on": "2027-11-12",
        "direction": "turn_down",
        "instructed_wh": "3000000",
        "delivered_wh": "2940000",
        "settlement_cents": "426.30",
    },
    "export_limit": {
        "site_id": "site1",
        "limit_w": "4500000",
        "effective_from": "2027-01-01",
        "effective_until": "2032-12-31",
        "agreement_ref": "CON-114",
    },
    "ancillary_contract": {
        "site_id": "site1",
        "service": "frequency_response",
        "capacity_w": "1000000",
        "availability_cents_per_mw_month": "8200.00",
        "starts_on": "2027-04-01",
        "ends_on": "2029-03-31",
    },
    "repowering_assessment": {
        "site_id": "site1",
        "assessed_on": "2027-12-10",
        "current_capacity_w": "4200000",
        "proposed_capacity_w": "5100000",
        "current_yield_kwh": "3900000",
        "projected_yield_kwh": "4850000",
    },
    "module_replacement_programme": {
        "site_id": "site1",
        "modules_planned": "4200",
        "modules_replaced": "0",
        "starts_on": "2028-03-01",
        "finishes_on": "2028-06-30",
        "budget_cents": "640000.00",
    },
    "inverter_upgrade": {
        "site_id": "site1",
        "old_model": "INV-50K-G2",
        "new_model": "INV-60K-G3",
        "old_capacity_w": "4000000",
        "new_capacity_w": "4600000",
        "upgraded_on": "2028-05-15",
    },
    "yield_uplift_record": {
        "site_id": "site1",
        "measured_from": "2028-07-01",
        "measured_until": "2029-06-30",
        "baseline_kwh": "3900000",
        "actual_kwh": "4780000",
    },
}


def seed_payload(entity: str, **over: str) -> dict[str, str]:
    """Standard seed payload for an entity, with caller overrides."""
    return {**SEED_DEFAULTS[entity], **over}


_SEED_IDS = {
    "warranty": "w1",
    "invoice": "inv1",
    "milestone": "ms1",
    "spare_part": "mc4",
    "stock_movement": "sm1",
    "meter_reading": "mr1",
    "yield_estimate": "ye1",
    "maintenance_plan": "mp1",
    "fault_ticket": "ft1",
    "task": "t1",
    "monitoring_alert": "al1",
    "training_record": "tr1",
    "sla_credit": "sla1",
    "incident_report": "ir1",
    "ppe_item": "ppe1",
    "assignment": "as1",
    "crew": "crew-a",
    "contract_renewal": "cr1",
    "performance_guarantee": "pg1",
    "goods_receipt": "gr1",
    "rma_shipment": "ship1",
    "claim_assessment": "ca1",
    "dispatch_schedule": "ds1",
    "dispatch_event": "de1",
    "portal_access": "pa1",
    "portal_export": "pe1",
    "permit": "pm1",
    "grid_connection": "gc1",
    "commissioning_test": "ct1",
    "inspection": "in1",
    "telemetry_import": "ti1",
    "maintenance_visit": "mv1",
    "rma": "rma1",
    "payment": "pay1",
    "document": "doc1",
    "safety_permit": "sp1",
    "installed_asset": "asset1",
    "string_layout": "sl1",
    "quote_line": "ql1",
    "service_contract": "sc1",
    "supplier": "sup1",
    "purchase_order": "po1",
    "purchase_line": "pl1",
    "toolbox_talk": "tt1",
    "staff": "boss",
    "customer": "acme",
    "site": "site1",
    "survey": "sv1",
    "panel_model": "p550",
    "inverter_model": "inv10",
    "battery_model": "bat10",
    "quote": "q1",
    "project": "pr1",
    "cleaning_visit": "cv1",
    "vegetation_survey": "vs1",
    "import_run": "run1",
    "quarantine_record": "qr1",
    "lead": "lead1",
    "opportunity": "opp1",
    "sales_activity": "act1",
    "campaign": "camp1",
    "asset_component": "comp1",
    "asset_transfer": "xfer1",
    "asset_retirement": "ret1",
    "asset_valuation": "val1",
    "tariff_plan": "plan1",
    "tariff_period": "per1",
    "optimisation_run": "opt1",
    "savings_commitment": "save1",
    "energy_community": "comm1",
    "community_member": "member1",
    "allocation_period": "alloc1",
    "member_bill": "mbill1",
    "charge_point": "cp1",
    "charging_session": "sess1",
    "roaming_partner": "roam1",
    "charging_tariff": "ctariff1",
    "land_lease": "lease1",
    "easement": "ease1",
    "rent_review": "review1",
    "reinstatement_bond": "bond1",
    "insurance_policy": "pol1",
    "policy_endorsement": "end1",
    "claim_notice": "claim1",
    "claim_payment": "cpay1",
    "firmware_release": "fw1",
    "patch_campaign": "patch1",
    "access_review": "review-access1",
    "vendor_risk_assessment": "risk1",
    "subcontractor": "sub1",
    "timesheet": "ts1",
    "expense_claim": "exp1",
    "vehicle": "van1",
    "calibration_certificate": "cert1",
    "lab_test": "lab1",
    "structural_assessment": "struct1",
    "tool_asset": "tool1",
    "habitat_survey": "hab1",
    "biodiversity_action": "bio1",
    "noise_assessment": "noise1",
    "glare_assessment": "glare1",
    "decommissioning_plan": "decom1",
    "recycling_batch": "rec1",
    "waste_transfer_note": "wtn1",
    "material_recovery_record": "mrr1",
    "audit_programme": "aud1",
    "audit_finding": "find1",
    "corrective_action": "ca1",
    "compliance_obligation": "obl1",
    "drone_flight": "flight1",
    "thermography_survey": "therm1",
    "defect_finding": "defect1",
    "imagery_delivery": "img1",
    "obsolescence_notice": "obs1",
    "last_time_buy": "ltb1",
    "spare_forecast": "fc1",
    "supersession": "sup1",
    "access_track": "track1",
    "laydown_area": "lay1",
    "traffic_management_plan": "tmp1",
    "delivery_booking": "del1",
    "abnormal_load": "abn1",
    "flood_risk_assessment": "flood1",
    "drainage_plan": "drain1",
    "watercourse_consent": "wc1",
    "silt_control": "silt1",
    "water_quality_sample": "wq1",
    "curtailment_instruction": "cur1",
    "flexibility_offer": "flex1",
    "balancing_action": "bal1",
    "export_limit": "exp1",
    "ancillary_contract": "anc1",
    "repowering_assessment": "rep1",
    "module_replacement_programme": "mrp1",
    "inverter_upgrade": "invup1",
    "yield_uplift_record": "uplift1",
}


def _seed_maker(entity: str) -> Callable[..., dict[str, object]]:
    """Maker for one seed-registry entity with its standard id."""

    def maker(
        engine: Engine, record_id: str | None = None, actor: str = "boss", **over: str
    ) -> dict[str, object]:
        return _make(
            engine, entity, record_id or _SEED_IDS[entity], SEED_DEFAULTS[entity], over, actor
        )

    return maker


for _entity in SEED_DEFAULTS:
    globals()[f"make_{_entity}"] = _seed_maker(_entity)

make_panel = _seed_maker("panel_model")
make_inverter = _seed_maker("inverter_model")
make_battery = _seed_maker("battery_model")


def make_admin(engine: Engine, actor: str = "boss") -> None:
    """Register the first admin staff record under its own name."""
    _seed_maker("staff")(engine, actor, actor=actor)


def refuses(call: Callable[[], object]) -> None:
    """Assert a call raises a typed errors.InputError, whatever its code."""
    from solarline import errors

    with pytest.raises(errors.InputError):
        call()


def seed_warranty_rma(engine: Engine) -> None:
    """Warranty w1 with raised RMA rma1, the returns base state."""
    _seed_maker("warranty")(engine, starts_on="2027-02-12", expires_on="2052-02-12")
    create(
        engine,
        "rma",
        "rma1",
        warranty_id="w1",
        fault_summary="Cracked",
        raised_on="2027-04-01",
        claim_value_cents="100.00",
    )


def seed_active_dispatch(engine: Engine) -> None:
    """Battery model plus active dispatch schedule ds1."""
    make_battery(engine)
    _seed_maker("dispatch_schedule")(engine)
    engine.transition("dispatch_schedule", "ds1", "active", "boss")


def seed_active_portal(engine: Engine) -> None:
    """Active portal access pa1 for the seeded customer."""
    _seed_maker("portal_access")(engine)
    engine.transition("portal_access", "pa1", "active", "boss")


def build_standard_quote(
    engine: Engine, battery: str | None = "bat10", discount_bp: int = 1000, tax_bp: int = 2000
) -> dict[str, object]:
    """Price the standard 19-panel quote q1 from the seeded catalogue."""
    from solarline import services_design

    return services_design.build_quote(
        engine,
        "q1",
        "acme",
        "site1",
        "p550",
        19,
        "inv10",
        battery,
        592000,
        discount_bp,
        tax_bp,
        "2027-01-31",
        "boss",
    )


def make_staff_member(engine: Engine, staff_id: str, name: str, role: str) -> None:
    """Register one non-admin staff record with its standard email."""
    _seed_maker("staff")(engine, staff_id, full_name=name, role=role)


def small_invoice(engine: Engine, due_on: str) -> None:
    """Issued ten-dollar invoice inv1 for diary and ageing books."""
    _seed_maker("invoice")(
        engine,
        "inv1",
        number="INV-1",
        subtotal_cents="10.00",
        tax_bp="0",
        total_cents="10.00",
        issued_on="2027-01-01",
        due_on=due_on,
    )
    engine.transition("invoice", "inv1", "issued", "boss")


def seed_allocated_community(engine: Engine) -> None:
    """Active community comm1 with member1 allocated and billed."""
    from solarline import services_community

    _seed_maker("energy_community")(engine)
    _seed_maker("community_member")(engine)
    services_community.admit_member(engine, "member1", "boss")
    services_community.activate_community(engine, "comm1", "boss")
    _seed_maker("allocation_period")(engine)
    services_community.allocate_period(engine, "alloc1", "2027-04-05", "2027-04-19", "boss")


def cli_seed_record(run_cli: RunCli, entity: str, record_id: str) -> None:
    """Create one standard seed record through the CLI."""
    code, _, err = cli_create_attempt(run_cli, entity, record_id)
    assert code == 0, err


def seed_live_charging(engine: Engine) -> None:
    """Active tariff ctariff1 and active charge point cp1."""
    from solarline import services_charging

    _seed_maker("roaming_partner")(engine)
    _seed_maker("charging_tariff")(engine)
    services_charging.activate_charging_tariff(engine, "ctariff1", "boss")
    _seed_maker("charge_point")(engine)
    services_charging.activate_charge_point(engine, "cp1", "boss")
