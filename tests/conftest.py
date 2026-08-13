"""Shared fixtures: fresh migrated store, engine and CLI runner."""

from __future__ import annotations

import json
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from pathlib import Path

import pytest

from solarline import errors, schema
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


_catalog = build_catalog()

# Seed values in catalog field order; None omits an optional field.
# Field names live once, in the catalog declarations.
_SEED_ROWS: dict[str, tuple[str | None, ...]] = {
    "warranty": ("site1", "panel", "Helios", None, "2020-01-01", "2025-01-01", "100.00"),
    "invoice": ("acme", None, "INV-001", "100.00", "2000", "120.00", "2027-02-12", "2027-03-14"),
    "milestone": ("pr1", "Signing", "3000", "2700.00", "2027-02-01", "signing"),
    "spare_part": ("MC4-SET", "MC4 pair", "connector", "5", "3.50"),
    "stock_movement": ("mc4", "receipt", "50", "2027-04-02", None, None),
    "meter_reading": ("site1", "generation", "2027-03-15", "42000", "measured"),
    "yield_estimate": ("site1", "sv1", "10000", "1500", "1400", "11610000", "9000"),
    "maintenance_plan": ("site1", "cleaning", "180", "2027-09-01", "150.00"),
    "fault_ticket": (
        "site1",
        "inverter",
        "major",
        "Offline",
        "2027-04-01",
        "2027-04-03",
        None,
        "1000",
    ),
    "task": ("Chase", None, None, "2027-01-15", "normal"),
    "monitoring_alert": ("site1", "offline", "2027-04-01", "1000", None),
    "training_record": ("boss", "first_aid", "2026-03-01", "2027-03-01", "MedSafe", "true"),
    "sla_credit": ("sc1", "2027-03-01", "2027-03-31", "9750", "9900", "60.00", "Outage"),
    "incident_report": (None, "boss", "2027-02-03", "near_miss", "minor", "Dropped tool", "0"),
    "ppe_item": ("boss", "harness", None, "2026-07-15", "2027-01-15", "true"),
    "assignment": ("pr1", "crew-a", "2027-02-01", "2027-02-05", "install"),
    "crew": ("Alpha", "boss", "4", "roof"),
    "contract_renewal": ("sc1", "2027-06-01", "2029-02-28", "2520.00", "500", None),
    "performance_guarantee": ("sc1", "11000000", "1", "5000", "1000.00", "2028-03-01"),
    "rma_shipment": (
        "rma1",
        "outbound",
        "FastFreight",
        "FF-100",
        "2027-04-05",
        "2027-04-09",
        "45.00",
        "1",
    ),
    "claim_assessment": (
        "w1",
        "rma1",
        "boss",
        "2027-04-03",
        "covered",
        "100.00",
        "0.00",
        "Manufacturing defect confirmed",
    ),
    "dispatch_schedule": (
        "site1",
        "bat10",
        "2027-04-01",
        "2027-09-30",
        "peak_shaving",
        "600",
        "1020",
        "2000",
        "1",
    ),
    "dispatch_event": (
        "ds1",
        "2027-04-02",
        "discharge",
        "8000",
        "5000",
        "9000",
        "2000",
        "12.00",
        "evening_peak",
    ),
    "portal_access": ("acme", "ops@acme.example", "full", "2027-04-01", "2028-04-01", "true"),
    "portal_export": (
        "acme",
        "site1",
        "generation",
        "2027-03-01",
        "2027-03-31",
        "31",
        "sha256:abc123",
        "2027-04-02",
    ),
    "goods_receipt": ("po1", "2027-02-20", "boss", "10", "0", None),
    "permit": ("site1", "building", "City", None, None, None, "10.00"),
    "grid_connection": ("site1", "GridCo", "8000", "three_phase", None, None, "10.00"),
    "commissioning_test": ("pr1", "boss", "polarity", "1", "ok", "1", "2027-02-10"),
    "inspection": ("site1", "boss", "handover", "2027-02-12", "100", "0", None),
    "telemetry_import": ("site1", "manual", "2027-03-01", "2027-03-31", "31", "31", None),
    "maintenance_visit": ("mp1", None, "2027-09-01", None, None),
    "rma": ("w1", "Cracked", "2027-04-01", None, "100.00"),
    "payment": ("inv1", "120.00", "2027-02-20", "card", None),
    "document": ("site1", "contract", "Contract", "files/contract.pdf", None),
    "safety_permit": ("pr1", "working_at_height", "boss", "2027-02-01", "2027-02-12", "true"),
    "installed_asset": ("site1", "inverter", None, "10000", "2027-02-12"),
    "string_layout": ("site1", "p550", "inv10", "18", "1", "896400", "9900"),
    "quote_line": ("q1", "panel", "Panels", "19", "120.00", "2280.00"),
    "service_contract": (
        "acme",
        "site1",
        "premium",
        "2400.00",
        "2027-03-01",
        "2028-02-29",
        "24",
        "9900",
        "2",
        "true",
    ),
    "supplier": ("Helios Direct", "sales@helios.example", "21", "9400", "modules", "50000.00"),
    "purchase_order": (
        "sup1",
        "PO-1001",
        "2027-02-01",
        "2027-02-22",
        "2280.00",
        "90.00",
        "2370.00",
        "net_30",
    ),
    "purchase_line": ("po1", None, "MC4 pairs", "50", "3.50", "175.00"),
    "toolbox_talk": (None, "boss", "2027-02-01", "Roof edge protection", "4", "true"),
    "staff": ("Boss", "admin", "{id}@example.com"),
    "customer": ("Acme", "commercial", "{id}@example.com", None, "50000.00"),
    "site": ("acme", "1 Solar Way", "30044000", "31235700", "roof", "400", "north"),
    "survey": ("site1", "{actor}", "2026-12-20", "30", "180", "1000", "sound", None),
    "panel_model": ("Helios", "H-550", "550", "22700", "2130", "49800", "13900", "120.00", "25"),
    "inverter_model": ("Voltwerk", "V-10K", "10000", "1000", "3", "9780", "three", "1800.00", "10"),
    "battery_model": ("Storecell", "S-10", "10240", "5000", "9000", "6000", "lfp", "3200.00", "10"),
    "quote": (
        "acme",
        "site1",
        None,
        "10000",
        "10000.00",
        "1000",
        "2000",
        "10800.00",
        "2027-01-31",
        "cash",
    ),
    "project": ("site1", None, "{actor}", "10000", "2027-02-01", "2027-02-12", "9000.00", "0"),
    "cleaning_visit": ("site1", None, "2027-05-01", None, "water", "800", "600", None, "180.00"),
    "vegetation_survey": ("site1", "boss", "2027-05-02", "4200", "350", "trim", "2027-11-02"),
    "import_run": ("customer", "crm-export", "2027-05-03", "10", "9", "1"),
    "lead": (
        "acme",
        "Lena Lead",
        "lena@example.com",
        "referral",
        "8000",
        "7000",
        "boss",
        "2027-01-05",
        "2027-01-12",
    ),
    "opportunity": ("lead1", "acme", "boss", "24000.00", "6000", "8000", "2027-03-01"),
    "sales_activity": ("opp1", "lead1", "boss", "call", "2027-01-20", None, None),
    "campaign": ("Spring roofs", "search", "5000.00", "1200.00", "40", "2027-01-01", "2027-03-31"),
    "asset_component": ("asset1", "fan", None, "2027-02-12", "1825", "250.00"),
    "asset_transfer": ("asset1", "site1", "site1", "2027-05-01", "repair", "80.00"),
    "asset_retirement": ("asset1", "2032-02-12", "recycled", "300.00", "120.00", None),
    "asset_valuation": ("asset1", "boss", "2027-06-01", "9000.00", "8500.00", "market"),
    "tariff_plan": ("acme", "GridCo", "TOU-2027", "0.45", "0.08", "2027-01-01", "2027-12-31"),
    "tariff_period": ("plan1", "peak", "1020", "1260", "0.42"),
    "optimisation_run": (
        "site1",
        "plan1",
        "load_shift",
        "2027-02-01",
        "2027-02-28",
        "18000",
        "15000",
        "120000",
    ),
    "savings_commitment": ("opt1", "acme", "25.00", None, "8000", "2027-03-01", None),
    "quarantine_record": ("run1", "customer", "bad1", "schema_violation", "email: not an email"),
    "energy_community": (
        "Riverside Solar Cooperative",
        "south",
        "cooperative",
        "250000",
        "250.00",
        "2026-06-01",
    ),
    "community_member": ("comm1", "acme", "10", "400", "2026-07-01", None),
    "allocation_period": ("comm1", "2027-03-01", "2027-03-31", "18000000", "17100000", "0.14"),
    "member_bill": ("member1", "alloc1", "684000", "95.76", "2027-04-05", "2027-04-19", None),
    "charge_point": ("site1", "CP-01", "22000", "type2", "2027-01-15"),
    "charging_session": ("cp1", "acme", "2027-03-10", "38500", "12", "17.33"),
    "roaming_partner": ("EuroCharge", "DE", "800", "2026-09-01", None),
    "charging_tariff": ("roam1", "Standard 2027", "0.45", "6.00", "2027-01-01", "2027-12-31"),
    "land_lease": (
        "site1",
        "Hartley Estates",
        "HE-114",
        "12000.00",
        "250",
        "2027-01-01",
        "2052-01-01",
        "2042-01-01",
    ),
    "easement": ("site1", "GridCo", "cable", "3000", "2027-02-01", None),
    "rent_review": ("lease1", "2032-01-01", "12000.00", "13200.00", None),
    "reinstatement_bond": ("site1", "Surety Mutual", "250000.00", "2027-01-15", "2052-06-01"),
    "insurance_policy": (
        "site1",
        "Helios Mutual",
        "HM-2027-114",
        "property",
        "5000000.00",
        "25000.00",
        "42000.00",
        "2027-01-01",
        "2028-01-01",
    ),
    "policy_endorsement": (
        "pol1",
        "limit_change",
        "2027-07-01",
        "1500.00",
        "5500000.00",
        "Battery extension added",
    ),
    "claim_notice": (
        "pol1",
        "2027-03-14",
        "2027-03-16",
        "180000.00",
        "Storm damage to tracker row",
    ),
    "claim_payment": ("claim1", "interim", "60000.00", None),
    "firmware_release": ("inverter", "4.2.1", "2027-03-01", "9f2ac41bd807e6a5", "true"),
    "patch_campaign": ("fw1", "site1", "2027-03-10", "120", "40", "0"),
    "access_review": ("portal", "boss", "2027-04-01", "0", "0"),
    "vendor_risk_assessment": ("sup1", "2027-02-01", "8200", "low", "2028-02-01"),
    "subcontractor": (
        "BrightSpark Electrical",
        "electrical",
        "ops@brightspark.example",
        "2027-12-31",
        "450.00",
    ),
    "timesheet": ("boss", None, "2027-03-08", "2400", "180"),
    "expense_claim": ("boss", "fuel", "86.40", "2027-03-09", "RCPT-114"),
    "vehicle": ("SL27 VAN", "van", "48200", "2027-11-01", "2027-12-01"),
    "calibration_certificate": (
        "Torque wrench",
        "TW-2214",
        "2027-02-01",
        "2028-02-01",
        "Metrology Ltd",
        "pass",
    ),
    "lab_test": ("site1", "SOIL-01", "soil_resistivity", "2027-02-10", "84", "ohm_m", "pass"),
    "structural_assessment": ("site1", "roof", "2027-02-12", "1450", "1800", "pass"),
    "tool_asset": ("Torque wrench", "TW-2214", "torque", "2028-02-01", "store"),
    "habitat_survey": ("site1", "2027-04-15", "grassland", "6200", "47"),
    "biodiversity_action": ("site1", "planting", "2027-10-01", "8500", None),
    "noise_assessment": ("site1", "2027-04-20", "Mill Cottage", "372", "400", "pass"),
    "glare_assessment": ("site1", "2027-04-22", "road", "35", "marginal"),
    "decommissioning_plan": ("site1", "2047-03-01", "2047-09-01", "4200", "92400", "185000.00"),
    "recycling_batch": ("site1", "module", "12000", "10800", "PanelCycle Ltd", "2027-05-10"),
    "waste_transfer_note": (
        "site1",
        "WTN-2047-001",
        "GreenHaul",
        "PanelCycle Ltd",
        "12000",
        "2027-05-10",
    ),
    "material_recovery_record": (
        "site1",
        "aluminium",
        "3400",
        "6120.00",
        "2027-05-20",
        "MetalWorks",
    ),
    "audit_programme": ("ISO 9001", "2027", "CertAssure", "2027-06-14"),
    "audit_finding": (
        "aud1",
        "minor",
        "7.1.5",
        "Calibration register incomplete",
        "2027-06-15",
        "2027-09-15",
    ),
    "corrective_action": ("find1", "boss", "Complete calibration register", "2027-08-31", None),
    "compliance_obligation": (
        "Environmental permit annual return",
        "permit",
        "boss",
        "2027-12-01",
        "365",
    ),
    "drone_flight": ("site1", "boss", "UAV-009", "2027-07-10", "95", "42"),
    "thermography_survey": ("site1", "flight1", "2027-07-10", "9850", "4200", "17"),
    "defect_finding": ("therm1", "hot_spot", "major", "17", "Block C row 12"),
    "imagery_delivery": ("therm1", "acme", "2027-07-15", "1840", "sha256:9f2c41aa07bd"),
    "obsolescence_notice": ("INV-50K-G2", "VoltEdge", "2027-08-01", "2027-11-30", "major"),
    "last_time_buy": ("obs1", "14", "3200.00", "2027-11-15", "12"),
    "spare_forecast": ("INV-50K-G2", "240", "180", "9", "15"),
    "supersession": (
        "INV-50K-G2",
        "INV-60K-G3",
        "adapter",
        "2028-01-01",
        "Mounting adapter and firmware profile required",
    ),
    "access_track": ("site1", "Main access", "850", "44000", "stone", "2027-09-01"),
    "laydown_area": ("site1", "North compound", "6000", "2400", "2027-09-01", "2028-03-31"),
    "traffic_management_plan": ("site1", "24", "44000", "TMP-01", "2027-08-15"),
    "delivery_booking": ("site1", "PanelWorks", "2027-09-10", "32000", "MOD-114"),
    "abnormal_load": ("site1", "TX-01", "68000", "18", "2027-09-20", "ESC-7"),
    "flood_risk_assessment": ("site1", "2027-10-05", "100", "180", "marginal"),
    "drainage_plan": ("site1", "42000", "65", "2900", "85"),
    "watercourse_consent": ("site1", "Mill Brook", "WC-2027-114", "2027-09-15", "2032-09-14"),
    "silt_control": ("site1", "silt_fence", "South boundary", "2027-09-20", "2027-10-20"),
    "water_quality_sample": ("site1", "2027-10-10", "142", "730", "pass"),
    "curtailment_instruction": (
        "site1",
        "CUR-2027-081",
        "2027-11-05",
        "2027-11-06",
        "2000000",
        "network_constraint",
    ),
    "flexibility_offer": ("site1", "local_flex", "2027-11-12", "1500000", "145.00", "120"),
    "balancing_action": ("site1", "2027-11-12", "turn_down", "3000000", "2940000", "426.30"),
    "export_limit": ("site1", "4500000", "2027-01-01", "2032-12-31", "CON-114"),
    "ancillary_contract": (
        "site1",
        "frequency_response",
        "1000000",
        "8200.00",
        "2027-04-01",
        "2029-03-31",
    ),
    "repowering_assessment": ("site1", "2027-12-10", "4200000", "5100000", "3900000", "4850000"),
    "module_replacement_programme": ("site1", "4200", "0", "2028-03-01", "2028-06-30", "640000.00"),
    "inverter_upgrade": ("site1", "INV-50K-G2", "INV-60K-G3", "4000000", "4600000", "2028-05-15"),
    "yield_uplift_record": ("site1", "2028-07-01", "2029-06-30", "3900000", "4780000"),
    "lightning_protection": ("site1", "II", "24", "2027-06-01", "2028-06-01"),
    "earthing_test": ("site1", "2027-06-10", "820", "1000", "pass"),
    "surge_device": ("site1", "Inverter station 1", "type1", "25", "2027-06-01", "2032-06-01"),
    "frequency_response_test": ("site1", "2027-05-10", "180", "250", "420", "400"),
    "voltage_dip_test": ("site1", "2027-05-11", "1500", "160", "150", "stayed_connected"),
    "power_quality_measurement": ("site1", "2027-05-12", "320", "72", "140", "pass"),
    "harmonic_assessment": ("site1", "2027-05-13", "310", "500", "5", "passive filter"),
    "roof_condition_survey": ("site1", "2027-05-10", "membrane", "22", "2", "sound"),
    "roof_load_assessment": ("site1", "14", "45", "90", "R. Iqbal"),
    "penetration_detail": ("site1", "PD-01", "48", "48", "flashing"),
    "membrane_inspection": ("site1", "2027-05-14", "3", "0", "2028-05-14"),
    "fire_risk_assessment": ("site1", "2027-05-10", "medium", "0", "2028-05-10"),
    "dc_isolator_inspection": ("site1", "ISO-1", "2027-05-15", "12", "50", "2028-05-15"),
    "thermal_runaway_plan": ("site1", "215", "6", "5", "aerosol"),
    "fire_break_inspection": ("site1", "2027-05-16", "4", "3", "0", "2027-11-16"),
    "power_purchase_agreement": ("site1", "GridCo", "8500", "4200", "2027-06-01", "2037-05-31"),
    "imbalance_settlement": ("site1", "2027-05-01", "350", "338", "1250.00"),
    "guarantee_of_origin": ("site1", "GO-2027-001", "1200", "2027-05-20", "2028-05-20"),
    "capacity_bid": ("site1", "CM-2028", "500", "640", "4200"),
    "carbon_inventory": ("site1", "2027", "4200", "1800", "26000"),
    "embodied_carbon_record": ("site1", "MOD-2027-A", "1200", "420", "504000"),
    "offset_retirement": ("site1", "OFF-991", "320", "2027-05-21", "Acme"),
    "avoided_emissions_statement": ("site1", "2027-01-01", "5100", "380", "1938000"),
    "complaint_case": ("acme", "2027-05-10", "performance", "medium", "2027-05-24"),
    "satisfaction_survey": ("acme", "2027-05-11", "9", "1", "1"),
    "escalation_record": ("acme", "2027-05-12", "2", "boss", "2027-05-19"),
    "service_credit_note": ("acme", "250.00", "1200.00", "2027-05-13", "outage"),
    "vehicle_inspection": ("AB12 CDE", "2027-05-10", "84200", "0", "2028-05-10"),
    "fuel_log": ("AB12 CDE", "2027-05-11", "452", "68.40", "84510"),
    "driver_licence_check": ("boss", "LIC-77", "2027-05-12", "2029-05-12", "0"),
    "vehicle_service_record": ("AB12 CDE", "2027-05-13", "85000", "420.00", "2028-05-13"),
    "warehouse_location": ("A-01-01", "A", "24", "24"),
    "cycle_count": ("A-01-01", "2027-05-10", "140", "140", "boss"),
    "pallet_record": ("PAL-001", "A-01-01", "640", "1000", "modules"),
    "goods_issue": ("site1", "MC4-SET", "25", "60", "2027-05-11"),
    "electrical_design_review": ("site1", "DWG-E-01", "3", "0", "M. Chen"),
    "cable_schedule": ("site1", "DC-STR-01", "85", "60", "120", "200"),
    "protection_coordination_study": ("site1", "2027-05-10", "4200", "6300", "180"),
    "earthing_design": ("site1", "8", "10000", "7200", "SOIL-1"),
    "snow_load_assessment": ("site1", "60", "90", "12000", "2027-05-10"),
    "wind_uplift_test": ("site1", "2027-05-11", "2400", "1800", "0"),
    "hail_resistance_record": ("site1", "MOD-HAIL", "35", "25", "0"),
    "storm_damage_inspection": ("site1", "2027-05-12", "6", "2", "2027-05-13"),
    "competency_assessment": ("boss", "dc_isolation", "2027-05-10", "9200", "8000"),
    "apprenticeship_record": ("boss", "electrical_l3", "2026-09-01", "1900", "1800"),
    "certification_renewal": (
        "boss",
        "working_at_height",
        "2027-06-30",
        "2027-05-20",
        "2030-05-20",
    ),
    "safety_drill": ("site1", "2027-05-14", "fire", "14", "210", "300"),
    "contract_dispute": ("acme", "2027-05-10", "45000.00", "delay", "2027-06-09"),
    "settlement_agreement": ("acme", "30000.00", "45000.00", "2027-05-20", "3"),
    "limitation_deadline": ("acme", "MAT-01", "2021-06-01", "2027-06-01", "boss"),
    "legal_notice": ("acme", "breach", "2027-05-15", "14", "2027-05-29"),
    "bank_mandate": ("NorthBank", "ACC-01", "3", "2", "2028-05-10"),
    "payment_run": ("2027-05-14", "26", "184000.00", "250000.00", "boss"),
    "fx_hedge": ("EURUSD", "50000000", "8000", "2027-11-30", "10850"),
    "credit_facility": ("NorthBank", "2000000.00", "650000.00", "2029-05-31", "275"),
    "shipment_plan": ("site1", "FastFreight", "42", "48", "2027-05-18"),
    "customs_entry": ("CUS-2027-01", "854143", "12400.00", "620000.00", "2027-05-19"),
    "freight_invoice": ("FastFreight", "FR-1001", "8400.00", "8000.00", "1000"),
    "route_survey": ("site1", "RTE-01", "26000", "30000", "2"),
    "data_logger": ("site1", "LOG-001", "32", "24", "2027-05-10"),
    "alarm_threshold": ("site1", "inverter_temp_c", "65", "80", "3"),
    "telemetry_gap": ("site1", "2027-05-11", "95", "95", "comms"),
    "scada_point": ("site1", "SCADA.PV.POWER", "analog", "60", "50"),
    "stakeholder_consultation": ("site1", "2027-05-01", "2027-06-12", "84", "7200"),
    "community_benefit_fund": ("site1", "25000.00", "9000.00", "2027", "Parish Trust"),
    "planning_objection": ("site1", "Resident A", "2027-05-15", "visual", "2027-06-14"),
    "neighbour_notification": ("site1", "2027-05-16", "240", "500", "letter"),
    "mounting_rail": ("site1", "RAIL-01", "4200", "1400", "1600"),
    "clamp_record": ("site1", "CLP-01", "140", "130", "96"),
    "ballast_block": ("site1", "BAL-01", "180", "160", "64"),
    "tracker_drive": ("site1", "TRK-01", "12", "16", "4", "10"),
    "derating_event": ("site1", "2027-07-15", "41", "8200", "340"),
    "fan_replacement": ("site1", "INV-01", "2027-05-20", "28400", "30000"),
    "capacitor_bank": ("site1", "CAP-01", "4700", "4000", "2027-05-21"),
    "firmware_config": ("site1", "INV-01", "export_limit_w", "8000", "10000"),
    "hedgerow_planting": ("site1", "420", "2100", "8800", "2027-03-15"),
    "pond_creation": ("site1", "380", "1200", "1", "2027-04-10"),
    "bat_box": ("site1", "BAT-01", "45", "30", "2027-05-01"),
    "wildflower_strip": ("site1", "2400", "18", "12", "2027-04-20"),
    "direct_debit_mandate": ("acme", "DD-001", "2027-05-01", "500000", "1200.00"),
    "late_payment_charge": ("acme", "2400.00", "32", "800", "16.85"),
    "refund_record": ("acme", "350.00", "1200.00", "2027-05-22", "overpayment"),
    "write_off": ("acme", "780.00", "410", "365", "boss"),
    "access_track_inspection": ("site1", "2027-06-10", "40", "75", "pass"),
    "drainage_ditch_clearance": ("site1", "2027-06-11", "850", "800", "2400.00"),
    "fence_inspection": ("site1", "2027-06-12", "0", "120", "intact"),
    "grazing_agreement": ("site1", "Hill Farm", "240", "300", "2028-06-30"),
    "outage_notice": ("site1", "2027-06-15", "6", "21", "14"),
    "switching_order": ("site1", "CKT-7", "2027-06-16", "12", "12"),
    "protection_setting": ("site1", "RLY-3", "420", "500", "2027-06-17"),
    "metering_point": ("site1", "MPAN-991", "4800", "4200", "2027-06-18"),
    "soiling_measurement": ("site1", "2027-06-20", "180", "300", "monitor"),
    "hotspot_scan": ("site1", "2027-06-21", "2", "1400", "2"),
    "connector_inspection": ("site1", "2027-06-22", "640", "3", "3"),
    "string_balance_test": ("site1", "2027-06-23", "240", "400", "96"),
    "permit_audit": ("site1", "2027-06-25", "18", "1", "1"),
    "lifting_plan": ("site1", "TX-40", "4200", "6000", "2027-06-26"),
    "confined_space_entry": ("site1", "CS-2", "2027-06-27", "2090", "1950"),
    "incident_action": ("site1", "IA-11", "2027-07-15", "2027-07-10", "done"),
    "tender_bid": ("acme", "TND-5", "840000.00", "780000.00", "2027-06-28"),
    "framework_agreement": ("acme", "FW-9", "5000000.00", "3200000.00", "2029-06-30"),
    "rebate_claim": ("acme", "42000.00", "51000.00", "2027-06-29", "volume_rebate"),
    "price_review": ("acme", "450", "600", "2027-07-01", "index_linked"),
    "battery_cycle_record": ("site1", "2027-07-01", "1240", "6000", "8000"),
    "battery_thermal_check": ("site1", "2027-07-02", "38", "45", "pass"),
    "state_of_health_test": ("site1", "2027-07-03", "9200", "8000", "1840"),
    "battery_augmentation": ("site1", "400", "350", "180000.00", "2027-09-30"),
    "charger_uptime_record": ("site1", "2027-07-05", "9850", "9700", "2"),
    "session_dispute": ("acme", "42.50", "38.00", "2027-07-06", "overstay_fee"),
    "roaming_settlement": ("ChargeNet", "12400.00", "1200", "10912.00", "2027-06-30"),
    "load_management_event": ("site1", "2027-07-07", "300", "350", "48"),
    "wash_water_record": ("site1", "2027-07-10", "4200", "5000", "1400"),
    "borehole_abstraction": ("site1", "2027-07-11", "86", "100", "BH-1"),
    "runoff_sample": ("site1", "2027-07-12", "42", "100", "pass"),
    "water_tank_level": ("site1", "2027-07-13", "6400", "2500", "WT-2"),
    "insurance_valuation": ("site1", "4200000.00", "4500000.00", "2027-07-15", "SurveyCo"),
    "spares_audit": ("site1", "2027-07-16", "212", "212", "0"),
    "tool_calibration": ("TQ-44", "2027-07-17", "2028-07-17", "120", "300"),
    "vehicle_replacement": ("VAN-7", "186000", "180000", "38000.00", "2027-10-31"),
    "arc_flash_study": ("site1", "2027-06-15", "640", "455", "cat2"),
    "thermal_scan": ("site1", "3", "5", "2027-08-01", "CAM-1"),
    "cooling_check": ("site1", "9200", "8500", "2027-08-02", "anemometer"),
    "heat_derating_review": ("site1", "640", "900", "2027-08-03", "38"),
    "junction_box_inspection": ("site1", "240", "2", "2027-08-04", "Rivera"),
    "thermal_remediation": ("site1", "12", "12", "2027-08-20", "4500.00"),
    "tracker_stow_test": ("site1", "180", "300", "2027-08-05", "WIND-1"),
    "tracker_drive_check": ("site1", "96", "1", "2027-08-06", "9900"),
    "backtracking_review": ("site1", "1250", "1000", "2027-08-07", "48"),
    "tracker_battery_swap": ("site1", "24", "24", "2027-08-25", "2100.00"),
    "tracker_angle_audit": ("site1", "420", "800", "2027-08-08", "INC-2"),
    "insulation_test": ("site1", "850", "100", "2027-08-09", "CKT-11"),
    "trench_inspection": ("site1", "750", "600", "2027-08-10", "TR-4"),
    "cable_joint_record": ("site1", "36", "36", "2027-08-11", "Okafor"),
    "cable_route_survey": ("site1", "1240", "1300", "2027-08-12", "180"),
    "cable_replacement": ("site1", "320", "320", "2027-08-28", "9800.00"),
    "earth_resistance_test": ("site1", "4200", "10000", "2027-08-13", "EL-1"),
    "electrode_inspection": ("site1", "64", "0", "2027-08-14", "Novak"),
    "bonding_audit": ("site1", "480", "3", "2027-08-15", "9940"),
    "lightning_down_conductor_check": ("site1", "28", "1", "2027-08-16", "DC-3"),
    "earth_grid_extension": ("site1", "540", "540", "2027-08-31", "7200.00"),
    "strike_counter_reading": ("site1", "2", "5", "2027-09-01", "SC-1"),
    "surge_device_check": ("site1", "140", "1", "2027-09-02", "SPD-7"),
    "air_terminal_audit": ("site1", "36", "0", "2027-09-03", "10000"),
    "surge_replacement": ("site1", "18", "18", "2027-09-20", "3600.00"),
    "lightning_risk_review": ("site1", "420", "800", "2027-09-04", "IEC-62305"),
    "drainage_check": ("site1", "22", "1", "2027-09-05", "DR-2"),
    "bund_inspection": ("site1", "12000", "10000", "2027-09-06", "BUND-1"),
    "flood_plan_review": ("site1", "9", "9", "2027-09-07", "FP-3"),
    "culvert_clearance": ("site1", "14", "14", "2027-09-25", "2900.00"),
    "water_level_sensor_check": ("site1", "16", "0", "2027-09-08", "9950"),
    "anchorage_check": ("site1", "640", "4", "2027-09-09", "ZN-A"),
    "racking_seismic_review": ("site1", "9800", "8200", "2027-09-10", "ASCE-7"),
    "post_event_inspection": ("site1", "48", "1", "2027-09-11", "4200"),
    "anchor_retorque": ("site1", "320", "320", "2027-09-28", "4100.00"),
    "foundation_movement_survey": ("site1", "6", "15", "2027-09-12", "SV-9"),
    "anemometer_check": ("site1", "180", "400", "2027-09-13", "AN-2"),
    "uplift_review": ("site1", "9800", "8400", "2027-09-14", "ZN-B"),
    "storm_securing": ("site1", "86", "86", "2027-09-15", "STM-1"),
    "wind_damage_survey": ("site1", "1200", "3", "2027-09-16", "118"),
    "clamp_replacement": ("site1", "480", "480", "2027-09-30", "5300.00"),
    "hail_assessment": ("site1", "900", "6", "2027-09-17", "32"),
    "glass_integrity_check": ("site1", "240", "2", "2027-09-18", "electroluminescence"),
    "hail_protection_review": ("site1", "9200", "8500", "2027-09-19", "INS-4"),
    "cracked_module_swap": ("site1", "42", "42", "2027-10-05", "12400.00"),
    "hail_sensor_check": ("site1", "8", "0", "2027-09-20", "9980"),
    "wash_cycle": ("site1", "48", "48", "2027-09-21", "9600"),
    "soiling_recovery_check": ("site1", "860", "700", "2027-09-22", "reference-cell"),
    "cleaning_water_account": ("site1", "42000", "50000", "2027-09-23", "1800.00"),
    "robot_cleaner_service": ("site1", "12", "12", "2027-10-10", "6700.00"),
    "cleaning_contract_review": ("acme", "1250", "900", "2027-09-24", "22000.00"),
    "array_mowing_round": ("site1", "42", "42", "2027-10-03", "3800.00"),
    "sheep_grazing_rotation": ("site1", "320", "300", "2027-10-04", "PAD-6"),
    "herbicide_application_record": ("site1", "85", "120", "2027-10-05", "CHEM-2"),
    "vegetation_shading_survey": ("site1", "340", "600", "2027-10-06", "14"),
    "firebreak_clearance": ("site1", "2400", "2400", "2027-10-07", "2600.00"),
    "invasive_species_treatment": ("site1", "140", "140", "2027-10-08", "KNOTWEED"),
    "hedgerow_trimming": ("site1", "850", "850", "2027-10-09", "1900.00"),
    "tree_canopy_assessment": ("site1", "420", "600", "2027-10-10", "TREE-9"),
    "ground_cover_sowing": ("site1", "7800", "7000", "2027-10-11", "260"),
    "erosion_control_works": ("site1", "26", "26", "2027-10-12", "5400.00"),
    "drone_survey_flight": ("site1", "38", "45", "2027-10-03", "PILOT-4"),
    "orthomosaic_delivery": ("site1", "128", "128", "2027-10-14", "4700.00"),
    "defect_annotation_batch": ("site1", "214", "214", "2027-10-05", "9400"),
    "image_georeferencing_run": ("site1", "4", "10", "2027-10-06", "WGS84"),
    "camera_calibration_record": ("site1", "3", "8", "2027-10-07", "rgb"),
    "flight_permission_grant": ("site1", "6", "6", "2027-10-08", "CAA-7"),
    "imagery_archive_transfer": ("site1", "840", "840", "2027-10-09", "1100.00"),
    "panel_defect_classification": ("site1", "9600", "9200", "2027-10-10", "3200"),
    "drone_battery_rotation": ("site1", "18", "24", "2027-10-11", "CHG-3"),
    "aerial_shading_capture": ("site1", "96", "96", "2027-10-12", "60"),
    "scada_alarm_triage": ("site1", "57", "57", "2027-10-03", "SHIFT-A"),
    "historian_data_backfill": ("site1", "18400", "18400", "2027-10-04", "9990"),
    "rtu_polling_audit": ("site1", "44", "44", "2027-10-05", "1"),
    "scada_time_sync_check": ("site1", "120", "500", "2027-10-06", "NTP-1"),
    "tag_mapping_review": ("site1", "2", "10", "2027-10-07", "PLANT-1"),
    "network_latency_probe": ("site1", "84", "250", "2027-10-08", "LINK-5"),
    "data_completeness_report": ("site1", "9850", "9700", "2027-10-09", "1260"),
    "inverter_control_command": ("site1", "12", "12", "2027-10-10", "setpoint"),
    "scada_access_review": ("site1", "38", "38", "2027-10-15", "3200.00"),
    "alarm_threshold_tuning": ("site1", "9", "12", "2027-10-12", "ENG-8"),
    "metered_generation_settlement": ("acme", "1840", "1840", "2027-10-07", "92000.00"),
    "imbalance_charge_review": ("acme", "4200", "6000", "2027-10-08", "3100.00"),
    "ppa_invoice_run": ("acme", "24", "24", "2027-10-16", "148000.00"),
    "curtailment_compensation_claim": ("acme", "310", "400", "2027-10-10", "18600.00"),
    "availability_payment_calculation": ("acme", "9820", "9600", "2027-10-11", "27400.00"),
    "deemed_generation_estimate": ("site1", "145", "200", "2027-10-12", "PRORATA"),
    "tariff_rate_application": ("acme", "320", "500", "2027-10-13", "66300.00"),
    "settlement_reconciliation": ("acme", "640", "640", "2027-10-14", "3"),
    "credit_note_issuance": ("acme", "7", "10", "2027-10-15", "8400.00"),
    "payment_run_authorisation": ("acme", "58", "58", "2027-10-17", "231000.00"),
    "export_meter_reading": ("site1", "48200", "60000", "2027-10-03", "EXP-1"),
    "curtailment_instruction_log": ("site1", "9", "9", "2027-10-04", "850"),
    "grid_compliance_certificate": ("site1", "9900", "9500", "2027-10-05", "G99"),
    "reactive_power_dispatch": ("site1", "1250", "1800", "2027-10-06", "lagging"),
    "frequency_response_event": ("site1", "6", "10", "2027-10-07", "49800"),
    "export_limit_breach_review": ("site1", "4200", "5000", "2027-10-08", "FEEDER-2"),
    "connection_agreement_renewal": ("acme", "34", "34", "2027-10-18", "9800.00"),
    "outage_notification_dispatch": ("acme", "120", "120", "2027-10-10", "EMAIL"),
    "ramp_rate_assessment": ("site1", "180", "300", "2027-10-11", "9950"),
    "power_quality_survey": ("site1", "240", "500", "2027-10-12", "PQA-3"),
    "nameplate_capacity_audit": ("site1", "4950", "5000", "2027-10-01", "NP-7"),
    "export_capacity_test": ("site1", "4800", "5000", "2027-10-02", "400"),
    "availability_capacity_claim": ("acme", "9650", "9500", "2027-10-03", "18400.00"),
    "curtailment_capacity_notice": ("site1", "1200", "1200", "2027-10-04", "TSO-3"),
    "capacity_upgrade_plan": ("site1", "800", "800", "2027-10-20", "96250.00"),
    "inverter_loading_balance": ("site1", "1320", "1500", "2027-10-05", "96"),
    "capacity_factor_review": ("site1", "2410", "2300", "2027-10-06", "512300.00"),
    "grid_capacity_reservation": ("site1", "4000", "4500", "2027-10-07", "27000.00"),
    "peak_capacity_dispatch": ("site1", "3600", "3600", "2027-10-08", "MKT-9"),
    "capacity_shortfall_notice": ("site1", "140", "250", "2027-10-09", "320"),
    "spare_module_reserve": ("site1", "320", "300", "2027-10-01", "STORE-A"),
    "inverter_spare_stock": ("site1", "14", "12", "2027-10-02", "68400.00"),
    "battery_reserve_hold": ("site1", "7200", "6000", "2027-10-03", "18"),
    "contingency_reserve_fund": ("site1", "125000.00", "120000.00", "2027-10-04", "ACC-41"),
    "reserve_capacity_bid": ("site1", "2000", "2200", "2027-10-05", "15600.00"),
    "genset_fuel_reserve": ("site1", "4200", "3600", "2027-10-06", "TANK-2"),
    "cleaning_water_reserve": ("site1", "28000", "24000", "2027-10-07", "8600"),
    "crew_reserve_roster": ("site1", "9", "8", "2027-10-08", "REG-N"),
    "reserve_replacement_schedule": ("site1", "26", "26", "2027-10-21", "43100.00"),
    "insurance_reserve_estimate": ("site1", "88000.00", "80000.00", "2027-10-09", "9100"),
    "frequency_response_delivery": ("site1", "1500", "1500", "2027-10-01", "9750"),
    "reactive_power_support": ("site1", "820", "800", "2027-10-02", "FDR-6"),
    "voltage_control_service": ("site1", "240", "500", "2027-10-03", "11"),
    "black_start_drill": ("site1", "420", "900", "2027-10-04", "GEN-1"),
    "inertia_emulation_setting": ("site1", "6800", "6500", "2027-10-05", "INV-12"),
    "ancillary_service_offer": ("site1", "18", "20", "2027-10-06", "9400.00"),
    "fast_frequency_reserve": ("site1", "900", "900", "2027-10-07", "8"),
    "power_factor_correction": ("site1", "9850", "9600", "2027-10-08", "6"),
    "ancillary_revenue_settlement": ("acme", "42750.00", "42750.00", "2027-10-09", "ST-88"),
    "grid_support_dispatch": ("site1", "1100", "1100", "2027-10-22", "7800.00"),
    "carbon_offset_purchase": ("site1", "2400", "2400", "2027-10-01", "38400.00"),
    "offset_retirement_certificate": ("site1", "1800", "1800", "2027-10-02", "REG-UK"),
    "renewable_certificate_sale": ("acme", "3200", "3600", "2027-10-03", "57600.00"),
    "emissions_offset_audit": ("site1", "1950", "2100", "2027-10-04", "10000"),
    "guarantee_origin_transfer": ("acme", "8400", "9100", "2027-10-05", "GO-EU"),
    "offset_project_diligence": ("site1", "8600", "7500", "2027-10-06", "PRJ-14"),
    "biodiversity_offset_plan": ("site1", "42", "42", "2027-10-23", "51750.00"),
    "carbon_credit_issuance": ("site1", "1500", "1620", "2027-10-07", "24750.00"),
    "offset_shortfall_notice": ("acme", "60", "100", "2027-10-08", "450"),
    "net_zero_ledger_entry": ("site1", "120", "500", "2027-10-09", "NZ-2027"),
    "module_recycling_batch": ("site1", "640", "680", "2027-10-01", "19200.00"),
    "glass_recovery_yield": ("site1", "8800", "8000", "2027-10-02", "54"),
    "aluminium_frame_recovery": ("site1", "598", "640", "2027-10-03", "4784"),
    "hazardous_waste_manifest": ("site1", "36", "36", "2027-10-04", "MAN-51"),
    "panel_reuse_grading": ("site1", "420", "168", "2027-10-05", "4000"),
    "recycling_contractor_audit": ("site1", "9400", "9000", "2027-10-06", "CON-8"),
    "battery_recycling_shipment": ("site1", "2400", "2600", "2027-10-07", "road"),
    "silicon_recovery_trial": ("site1", "9650", "9400", "2027-10-08", "LAB-3"),
    "end_of_life_provision": ("site1", "210000.00", "198000.00", "2027-10-09", "340"),
    "decommissioning_waste_plan": ("site1", "860", "860", "2027-10-24", "73400.00"),
    "array_disconnection_record": ("site1", "96", "96", "2027-10-02", "ISO-14"),
    "module_dismantling_batch": ("site1", "1840", "1840", "2027-10-03", "26500.00"),
    "inverter_decommissioning_record": ("site1", "24", "24", "2027-10-04", "SWG-8"),
    "mounting_post_extraction": ("site1", "1260", "1260", "2027-10-05", "84"),
    "buried_cable_recovery": ("site1", "9400", "9400", "2027-10-06", "18750.00"),
    "land_restoration_survey": ("site1", "8800", "8000", "2027-10-07", "42"),
    "site_handover_inspection": ("site1", "37", "37", "2027-10-21", "15000.00"),
    "decommissioning_bond_release": ("acme", "45000.00", "50000.00", "2027-10-08", "BG-31"),
    "asbestos_sheet_clearance": ("site1", "148", "148", "2027-10-09", "ACR-5"),
    "grid_disconnection_certificate": ("site1", "6", "6", "2027-10-10", "DNO-2"),
    "optimizer_retrofit_batch": ("site1", "720", "720", "2027-10-02", "38400.00"),
    "inverter_upgrade_record": ("site1", "1500", "1320", "2027-10-03", "INV-X9"),
    "bifacial_panel_retrofit": ("site1", "960", "960", "2027-10-04", "780"),
    "tracker_controller_retrofit": ("site1", "48", "48", "2027-10-05", "9650"),
    "monitoring_gateway_retrofit": ("site1", "18", "18", "2027-10-06", "FW-4.2"),
    "battery_storage_retrofit": ("site1", "2150", "2000", "2027-10-07", "412000.00"),
    "dc_combiner_rewiring": ("site1", "36", "36", "2027-10-08", "864"),
    "roof_rail_reinforcement": ("site1", "420", "420", "2027-10-09", "27600.00"),
    "retrofit_commissioning_test": ("site1", "64", "64", "2027-10-22", "ENG-17"),
    "retrofit_yield_uplift_review": ("acme", "1120", "900", "2027-10-10", "58500.00"),
    "islanding_test_record": ("site1", "380", "450", "2027-10-03", "ISL-1"),
    "microgrid_dispatch_schedule": ("site1", "260", "320", "2027-10-04", "7400"),
    "community_load_metering": ("acme", "1240", "1240", "2027-10-05", "96750.00"),
    "grid_resynchronisation_test": ("site1", "42", "90", "2027-10-23", "REL-6"),
    "diesel_displacement_account": ("site1", "18400", "22000", "2027-10-06", "23920.00"),
    "snow_load_review_record": ("site1", "42", "60", "2027-11-01", "probe_grid"),
    "snow_clearing_round": ("site1", "64", "64", "2027-11-20", "3200.00"),
    "ice_dam_inspection": ("site1", "1", "3", "2027-11-03", "Novak"),
    "meltwater_drainage_check": ("site1", "18", "18", "2027-11-05", "MW-2"),
    "winter_yield_review": ("site1", "7100", "6500", "2027-11-07", "12"),
    "coating_thickness_check": ("site1", "86", "70", "2027-11-02", "DFT-4"),
    "rust_treatment_batch": ("site1", "140", "140", "2027-11-22", "5600.00"),
    "galvanising_audit": ("site1", "24", "24", "2027-11-04", "LAB-9"),
    "anode_replacement_record": ("site1", "36", "36", "2027-11-24", "2900.00"),
    "corrosion_rate_review": ("site1", "18", "30", "2027-11-06", "CPN-3"),
    "bird_deterrent_install": ("site1", "220", "220", "2027-11-25", "4100.00"),
    "nesting_survey": ("site1", "2", "4", "2027-11-08", "Harper"),
    "rodent_control_visit": ("site1", "48", "48", "2027-11-10", "3"),
    "cable_gnaw_inspection": ("site1", "180", "1", "2027-11-12", "Rivera"),
    "pest_treatment_record": ("site1", "16", "16", "2027-11-27", "1800.00"),
    "harmonic_survey": ("site1", "320", "500", "2027-11-09", "PQA-7"),
    "filter_tuning_record": ("site1", "8", "8", "2027-11-28", "6400.00"),
    "flicker_assessment": ("site1", "640", "1000", "2027-11-11", "FLK-2"),
    "capacitor_bank_check": ("site1", "36", "0", "2027-11-13", "Novak"),
    "power_quality_report": ("site1", "4", "10", "2027-11-15", "PQ-11"),
    "insulation_resistance_test": ("site1", "420", "100", "2027-11-14", "IR-5"),
    "partial_discharge_survey": ("site1", "180", "500", "2027-11-16", "PD-8"),
    "cable_ageing_review": ("site1", "3800", "6000", "2027-11-18", "9"),
    "joint_replacement_record": ("site1", "22", "22", "2027-11-29", "8700.00"),
    "sheath_integrity_check": ("site1", "54", "1", "2027-11-20", "Harper"),
    "connector_torque_check": ("site1", "640", "2", "2027-11-17", "Rivera"),
    "mating_audit_record": ("site1", "320", "0", "2027-11-19", "MA-6"),
    "connector_replacement_batch": ("site1", "180", "180", "2027-11-30", "4600.00"),
    "contact_resistance_survey": ("site1", "240", "500", "2027-11-21", "CR-3"),
    "crimp_quality_check": ("site1", "96", "1", "2027-11-23", "LAB-4"),
    "breaker_timing_test": ("site1", "42", "80", "2027-11-22", "BT-9"),
    "busbar_inspection_record": ("site1", "88", "1", "2027-11-24", "Novak"),
    "mechanism_service_visit": ("site1", "14", "14", "2027-12-01", "7200.00"),
    "sf6_pressure_check": ("site1", "5600", "5000", "2027-11-26", "SF6-2"),
    "switchgear_cleaning_record": ("site1", "26", "26", "2027-12-02", "3900.00"),
    "oil_analysis_record": ("site1", "14", "25", "2027-11-25", "OIL-7"),
    "cooling_fan_check": ("site1", "12", "12", "2027-11-27", "Harper"),
    "tap_changer_service": ("site1", "480", "480", "2027-12-03", "9800.00"),
    "winding_temperature_review": ("site1", "78", "105", "2027-11-29", "WT-5"),
    "buchholz_relay_test": ("site1", "6", "0", "2027-12-01", "BR-3"),
    "relay_injection_test": ("site1", "42", "0", "2027-11-28", "RLY-6"),
    "setting_audit_record": ("site1", "128", "0", "2027-11-30", "SA-8"),
    "event_record_review": ("site1", "18", "18", "2027-12-02", "Novak"),
    "battery_trip_test": ("site1", "118000", "105000", "2027-12-04", "TV-4"),
    "relay_firmware_update": ("site1", "24", "24", "2027-12-04", "5100.00"),
    "fibre_loss_test": ("site1", "1800", "3000", "2027-12-01", "OTDR-2"),
    "radio_survey_record": ("site1", "68", "85", "2027-12-03", "RAD-7"),
    "network_latency_review": ("site1", "46", "120", "2027-12-05", "PRB-9"),
    "antenna_alignment_check": ("site1", "16", "0", "2027-12-07", "Harper"),
    "comms_cabinet_service": ("site1", "9", "9", "2027-12-05", "2700.00"),
    "pyranometer_calibration": ("site1", "140", "300", "2027-12-06", "CAL-8"),
    "anemometer_check_record": ("site1", "38", "42", "2027-12-08", "Rivera"),
    "temperature_sensor_audit": ("site1", "44", "1", "2027-12-10", "TSA-3"),
    "soiling_sensor_cleaning": ("site1", "18", "18", "2027-12-06", "1500.00"),
    "data_logger_service": ("site1", "11", "11", "2027-12-07", "2300.00"),
    "iv_curve_trace": ("site1", "96", "2", "2027-12-09", "IVT-5"),
    "string_current_comparison": ("site1", "280", "600", "2027-12-11", "clamp_meter"),
    "tracer_calibration_record": ("site1", "90", "200", "2027-12-13", "CAL-2"),
    "bypass_diode_test": ("site1", "144", "1", "2027-12-15", "Novak"),
    "module_flash_test_batch": ("site1", "60", "2", "2027-12-08", "7800.00"),
    "degradation_rate_review": ("site1", "52", "80", "2027-12-12", "7"),
    "light_induced_loss_check": ("site1", "160", "300", "2027-12-14", "iv_trace"),
    "potential_induced_review": ("site1", "210", "500", "2027-12-16", "PID-4"),
    "output_warranty_claim": ("site1", "42000", "48000", "2027-12-09", "6300.00"),
    "module_ageing_sample": ("site1", "36", "1", "2027-12-10", "5400.00"),
    "cctv_camera_check": ("site1", "28", "28", "2027-12-13", "Harper"),
    "intruder_alarm_test": ("site1", "16", "0", "2027-12-15", "ALM-6"),
    "patrol_round_record": ("site1", "22", "22", "2027-12-11", "1200.00"),
    "gate_motor_service": ("site1", "6", "6", "2027-12-12", "2100.00"),
    "security_lighting_audit": ("site1", "34", "34", "2027-12-17", "SLA-9"),
    "fence_line_inspection": ("site1", "2400", "18", "2027-12-14", "Rivera"),
    "mesh_repair_batch": ("site1", "46", "46", "2027-12-13", "3800.00"),
    "post_replacement_record": ("site1", "58", "58", "2027-12-14", "4400.00"),
    "signage_audit_record": ("site1", "72", "72", "2027-12-18", "SGN-4"),
    "barbed_wire_check": ("site1", "190", "2", "2027-12-20", "Novak"),
    "erosion_survey_record": ("site1", "3", "6", "2027-12-15", "Harper"),
    "gully_repair_batch": ("site1", "14", "14", "2027-12-15", "4700.00"),
    "ground_cover_assessment": ("site1", "7600", "6500", "2027-12-17", "quadrat"),
    "sediment_fence_check": ("site1", "850", "12", "2027-12-19", "Rivera"),
    "topsoil_restoration_record": ("site1", "9", "9", "2027-12-16", "6200.00"),
    "room_airflow_check": ("site1", "4200", "3500", "2027-12-16", "AF-7"),
    "filter_change_record": ("site1", "24", "24", "2027-12-17", "1900.00"),
    "room_temperature_review": ("site1", "31", "40", "2027-12-18", "RT-3"),
    "louvre_inspection_record": ("site1", "40", "1", "2027-12-20", "Novak"),
    "humidity_control_check": ("site1", "5200", "7000", "2027-12-22", "HU-5"),
    "generator_start_test": ("site1", "4", "4", "2027-12-17", "GEN-2"),
    "fuel_quality_check": ("site1", "120", "200", "2027-12-19", "FUEL-6"),
    "load_bank_run_record": ("site1", "180", "220", "2027-12-18", "8400.00"),
    "fuel_tank_inspection": ("site1", "3200", "5000", "2027-12-21", "Harper"),
    "generator_service_visit": ("site1", "18", "18", "2027-12-19", "5600.00"),
    "lockout_audit_record": ("site1", "64", "0", "2027-12-18", "Novak"),
    "isolation_verification": ("site1", "12", "12", "2027-12-20", "Rivera"),
    "tag_station_check": ("site1", "10", "10", "2027-12-22", "Harper"),
    "hasp_replacement_batch": ("site1", "40", "40", "2027-12-20", "1600.00"),
    "stored_energy_review": ("site1", "26", "0", "2027-12-24", "Novak"),
    "snag_list_record": ("site1", "14", "96", "2027-12-19", "Novak"),
    "defect_closure_batch": ("site1", "58", "58", "2027-12-21", "4900.00"),
    "handover_walk_record": ("site1", "12", "12", "2027-12-21", "Harper"),
    "punch_item_review": ("site1", "74", "74", "2027-12-23", "Rivera"),
    "completion_certificate_check": ("site1", "9", "9", "2027-12-22", "25000.00"),
    "data_subject_request": ("acme", "3", "3", "2027-12-23", "Harper"),
    "retention_review_record": ("site1", "420", "420", "2027-12-24", "Novak"),
    "access_audit_record": ("site1", "86", "2", "2027-12-26", "Rivera"),
    "consent_record_audit": ("acme", "240", "0", "2027-12-28", "Harper"),
    "breach_drill_record": ("site1", "16", "16", "2027-12-24", "3300.00"),
    "import_declaration_record": ("site1", "48", "48", "2027-12-25", "BRK-7"),
    "duty_payment_record": ("site1", "18400.00", "18400.00", "2027-12-25", "DUT-3"),
    "origin_certificate_check": ("site1", "36", "0", "2027-12-27", "Novak"),
    "bonded_warehouse_record": ("site1", "140", "220", "2027-12-26", "6100.00"),
    "tariff_classification_review": ("site1", "64", "64", "2027-12-29", "Harper"),
    "cycle_count_record": ("site1", "320", "320", "2027-12-26", "Rivera"),
    "variance_review_record": ("site1", "6", "20", "2027-12-28", "Novak"),
    "obsolescence_check_record": ("site1", "210", "8", "2027-12-30", "7400.00"),
    "bin_location_audit": ("site1", "180", "3", "2028-01-01", "Harper"),
    "stock_adjustment_record": ("site1", "24", "24", "2027-12-27", "2900.00"),
    "neighbour_notice_record": ("site1", "86", "86", "2027-12-28", "letter"),
    "community_meeting_record": ("site1", "42", "120", "2027-12-29", "Harper"),
    "complaint_handling_record": ("site1", "11", "11", "2027-12-29", "1700.00"),
    "stakeholder_visit_record": ("site1", "8", "8", "2027-12-30", "Novak"),
    "consent_condition_review": ("site1", "17", "17", "2027-12-31", "Rivera"),
    "panel_recycling_batch": ("site1", "340", "340", "2027-12-28", "9200.00"),
    "packaging_waste_record": ("site1", "820", "1100", "2027-12-29", "Novak"),
    "hazardous_consignment_record": ("site1", "26", "26", "2027-12-30", "HAZ-4"),
    "spill_response_drill": ("site1", "14", "14", "2027-12-31", "Rivera"),
    "waste_transfer_audit": ("site1", "96", "1", "2028-01-02", "Harper"),
    "authorisation_renewal_record": ("site1", "18", "18", "2027-12-28", "Novak"),
    "refresher_training_batch": ("site1", "42", "42", "2027-12-29", "3800.00"),
    "competency_assessment_record": ("site1", "24", "21", "2027-12-30", "Rivera"),
    "permit_holder_audit": ("site1", "36", "0", "2028-01-03", "Harper"),
    "induction_completion_record": ("site1", "27", "27", "2027-12-31", "Novak"),
    "drawing_register_review": ("site1", "220", "4", "2027-12-28", "Rivera"),
    "retention_disposal_record": ("site1", "64", "64", "2027-12-29", "2100.00"),
    "retrieval_audit_record": ("site1", "31", "31", "2027-12-30", "Harper"),
    "scan_quality_check": ("site1", "480", "6", "2028-01-04", "Novak"),
    "handover_pack_audit": ("site1", "58", "1", "2028-01-05", "Rivera"),
    "lease_obligation_review": ("site1", "23", "23", "2027-12-28", "Harper"),
    "boundary_inspection_record": ("site1", "64", "2", "2027-12-29", "Novak"),
    "rent_review_record": ("site1", "48200.00", "48200.00", "2027-12-30", "AGT-9"),
    "wayleave_audit_record": ("site1", "19", "0", "2028-01-06", "Rivera"),
    "land_restoration_check": ("site1", "38", "38", "2027-12-31", "16400.00"),
}

SEED_DEFAULTS: dict[str, dict[str, str]] = {
    name: {
        field.name: value
        for field, value in zip(_catalog.get(name).fields, row, strict=True)
        if value is not None
    }
    for name, row in _SEED_ROWS.items()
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
    "lightning_protection": "lp1",
    "earthing_test": "earth1",
    "surge_device": "spd1",
    "arc_flash_study": "arc1",
    "frequency_response_test": "r8gridcode1",
    "voltage_dip_test": "r8gridcode2",
    "power_quality_measurement": "r8gridcode3",
    "harmonic_assessment": "r8gridcode4",
    "roof_condition_survey": "r8roofing1",
    "roof_load_assessment": "r8roofing2",
    "penetration_detail": "r8roofing3",
    "membrane_inspection": "r8roofing4",
    "fire_risk_assessment": "r8fire1",
    "dc_isolator_inspection": "r8fire2",
    "thermal_runaway_plan": "r8fire3",
    "fire_break_inspection": "r8fire4",
    "power_purchase_agreement": "r8trading1",
    "imbalance_settlement": "r8trading2",
    "guarantee_of_origin": "r8trading3",
    "capacity_bid": "r8trading4",
    "carbon_inventory": "r8carbon1",
    "embodied_carbon_record": "r8carbon2",
    "offset_retirement": "r8carbon3",
    "avoided_emissions_statement": "r8carbon4",
    "complaint_case": "r8care1",
    "satisfaction_survey": "r8care2",
    "escalation_record": "r8care3",
    "service_credit_note": "r8care4",
    "vehicle_inspection": "r8fleetops1",
    "fuel_log": "r8fleetops2",
    "driver_licence_check": "r8fleetops3",
    "vehicle_service_record": "r8fleetops4",
    "warehouse_location": "r8warehouse1",
    "cycle_count": "r8warehouse2",
    "pallet_record": "r8warehouse3",
    "goods_issue": "r8warehouse4",
    "electrical_design_review": "r8design1",
    "cable_schedule": "r8design2",
    "protection_coordination_study": "r8design3",
    "earthing_design": "r8design4",
    "snow_load_assessment": "r8storm1",
    "wind_uplift_test": "r8storm2",
    "hail_resistance_record": "r8storm3",
    "storm_damage_inspection": "r8storm4",
    "competency_assessment": "r8academy1",
    "apprenticeship_record": "r8academy2",
    "certification_renewal": "r8academy3",
    "safety_drill": "r8academy4",
    "contract_dispute": "r8legal1",
    "settlement_agreement": "r8legal2",
    "limitation_deadline": "r8legal3",
    "legal_notice": "r8legal4",
    "bank_mandate": "r8treasury1",
    "payment_run": "r8treasury2",
    "fx_hedge": "r8treasury3",
    "credit_facility": "r8treasury4",
    "shipment_plan": "r8logistics1",
    "customs_entry": "r8logistics2",
    "freight_invoice": "r8logistics3",
    "route_survey": "r8logistics4",
    "data_logger": "r8telemetryops1",
    "alarm_threshold": "r8telemetryops2",
    "telemetry_gap": "r8telemetryops3",
    "scada_point": "r8telemetryops4",
    "stakeholder_consultation": "r8engagement1",
    "community_benefit_fund": "r8engagement2",
    "planning_objection": "r8engagement3",
    "neighbour_notification": "r8engagement4",
    "mounting_rail": "r8mounting1",
    "clamp_record": "r8mounting2",
    "ballast_block": "r8mounting3",
    "tracker_drive": "r8mounting4",
    "derating_event": "r8inverterops1",
    "fan_replacement": "r8inverterops2",
    "capacitor_bank": "r8inverterops3",
    "firmware_config": "r8inverterops4",
    "hedgerow_planting": "r8ecology1",
    "pond_creation": "r8ecology2",
    "bat_box": "r8ecology3",
    "wildflower_strip": "r8ecology4",
    "direct_debit_mandate": "r8billingops1",
    "late_payment_charge": "r8billingops2",
    "refund_record": "r8billingops3",
    "write_off": "r8billingops4",
    "access_track_inspection": "r8landops1",
    "drainage_ditch_clearance": "r8landops2",
    "fence_inspection": "r8landops3",
    "grazing_agreement": "r8landops4",
    "outage_notice": "r8gridops1",
    "switching_order": "r8gridops2",
    "protection_setting": "r8gridops3",
    "metering_point": "r8gridops4",
    "soiling_measurement": "r8panelops1",
    "hotspot_scan": "r8panelops2",
    "connector_inspection": "r8panelops3",
    "string_balance_test": "r8panelops4",
    "permit_audit": "r8safetyops1",
    "lifting_plan": "r8safetyops2",
    "confined_space_entry": "r8safetyops3",
    "incident_action": "r8safetyops4",
    "tender_bid": "r8commercialops1",
    "framework_agreement": "r8commercialops2",
    "rebate_claim": "r8commercialops3",
    "price_review": "r8commercialops4",
    "battery_cycle_record": "r8batteryops1",
    "battery_thermal_check": "r8batteryops2",
    "state_of_health_test": "r8batteryops3",
    "battery_augmentation": "r8batteryops4",
    "charger_uptime_record": "r8evops1",
    "session_dispute": "r8evops2",
    "roaming_settlement": "r8evops3",
    "load_management_event": "r8evops4",
    "wash_water_record": "r8waterops1",
    "borehole_abstraction": "r8waterops2",
    "runoff_sample": "r8waterops3",
    "water_tank_level": "r8waterops4",
    "insurance_valuation": "r8assetops1",
    "spares_audit": "r8assetops2",
    "tool_calibration": "r8assetops3",
    "vehicle_replacement": "r8assetops4",
    "thermal_scan": "r9thermalops1",
    "cooling_check": "r9thermalops2",
    "heat_derating_review": "r9thermalops3",
    "junction_box_inspection": "r9thermalops4",
    "thermal_remediation": "r9thermalops5",
    "tracker_stow_test": "r9trackerops1",
    "tracker_drive_check": "r9trackerops2",
    "backtracking_review": "r9trackerops3",
    "tracker_battery_swap": "r9trackerops4",
    "tracker_angle_audit": "r9trackerops5",
    "insulation_test": "r9cableops1",
    "trench_inspection": "r9cableops2",
    "cable_joint_record": "r9cableops3",
    "cable_route_survey": "r9cableops4",
    "cable_replacement": "r9cableops5",
    "earth_resistance_test": "r9earthingops1",
    "electrode_inspection": "r9earthingops2",
    "bonding_audit": "r9earthingops3",
    "lightning_down_conductor_check": "r9earthingops4",
    "earth_grid_extension": "r9earthingops5",
    "strike_counter_reading": "r9lightningops1",
    "surge_device_check": "r9lightningops2",
    "air_terminal_audit": "r9lightningops3",
    "surge_replacement": "r9lightningops4",
    "lightning_risk_review": "r9lightningops5",
    "drainage_check": "r9floodops1",
    "bund_inspection": "r9floodops2",
    "flood_plan_review": "r9floodops3",
    "culvert_clearance": "r9floodops4",
    "water_level_sensor_check": "r9floodops5",
    "anchorage_check": "r9seismicops1",
    "racking_seismic_review": "r9seismicops2",
    "post_event_inspection": "r9seismicops3",
    "anchor_retorque": "r9seismicops4",
    "foundation_movement_survey": "r9seismicops5",
    "anemometer_check": "r9windops1",
    "uplift_review": "r9windops2",
    "storm_securing": "r9windops3",
    "wind_damage_survey": "r9windops4",
    "clamp_replacement": "r9windops5",
    "hail_assessment": "r9hailops1",
    "glass_integrity_check": "r9hailops2",
    "hail_protection_review": "r9hailops3",
    "cracked_module_swap": "r9hailops4",
    "hail_sensor_check": "r9hailops5",
    "wash_cycle": "r9cleaningops1",
    "soiling_recovery_check": "r9cleaningops2",
    "cleaning_water_account": "r9cleaningops3",
    "robot_cleaner_service": "r9cleaningops4",
    "cleaning_contract_review": "r9cleaningops5",
    "array_mowing_round": "r9vegetationops1",
    "sheep_grazing_rotation": "r9vegetationops2",
    "herbicide_application_record": "r9vegetationops3",
    "vegetation_shading_survey": "r9vegetationops4",
    "firebreak_clearance": "r9vegetationops5",
    "invasive_species_treatment": "r9vegetationops6",
    "hedgerow_trimming": "r9vegetationops7",
    "tree_canopy_assessment": "r9vegetationops8",
    "ground_cover_sowing": "r9vegetationops9",
    "erosion_control_works": "r9vegetationops10",
    "drone_survey_flight": "r9imageryops1",
    "orthomosaic_delivery": "r9imageryops2",
    "defect_annotation_batch": "r9imageryops3",
    "image_georeferencing_run": "r9imageryops4",
    "camera_calibration_record": "r9imageryops5",
    "flight_permission_grant": "r9imageryops6",
    "imagery_archive_transfer": "r9imageryops7",
    "panel_defect_classification": "r9imageryops8",
    "drone_battery_rotation": "r9imageryops9",
    "aerial_shading_capture": "r9imageryops10",
    "scada_alarm_triage": "r9scadaops1",
    "historian_data_backfill": "r9scadaops2",
    "rtu_polling_audit": "r9scadaops3",
    "scada_time_sync_check": "r9scadaops4",
    "tag_mapping_review": "r9scadaops5",
    "network_latency_probe": "r9scadaops6",
    "data_completeness_report": "r9scadaops7",
    "inverter_control_command": "r9scadaops8",
    "scada_access_review": "r9scadaops9",
    "alarm_threshold_tuning": "r9scadaops10",
    "metered_generation_settlement": "r9settlementops1",
    "imbalance_charge_review": "r9settlementops2",
    "ppa_invoice_run": "r9settlementops3",
    "curtailment_compensation_claim": "r9settlementops4",
    "availability_payment_calculation": "r9settlementops5",
    "deemed_generation_estimate": "r9settlementops6",
    "tariff_rate_application": "r9settlementops7",
    "settlement_reconciliation": "r9settlementops8",
    "credit_note_issuance": "r9settlementops9",
    "payment_run_authorisation": "r9settlementops10",
    "export_meter_reading": "r9exportops1",
    "curtailment_instruction_log": "r9exportops2",
    "grid_compliance_certificate": "r9exportops3",
    "reactive_power_dispatch": "r9exportops4",
    "frequency_response_event": "r9exportops5",
    "export_limit_breach_review": "r9exportops6",
    "connection_agreement_renewal": "r9exportops7",
    "outage_notification_dispatch": "r9exportops8",
    "ramp_rate_assessment": "r9exportops9",
    "power_quality_survey": "r9exportops10",
    "nameplate_capacity_audit": "r9capacityops1",
    "export_capacity_test": "r9capacityops2",
    "availability_capacity_claim": "r9capacityops3",
    "curtailment_capacity_notice": "r9capacityops4",
    "capacity_upgrade_plan": "r9capacityops5",
    "inverter_loading_balance": "r9capacityops6",
    "capacity_factor_review": "r9capacityops7",
    "grid_capacity_reservation": "r9capacityops8",
    "peak_capacity_dispatch": "r9capacityops9",
    "capacity_shortfall_notice": "r9capacityops10",
    "spare_module_reserve": "r9reserveops1",
    "inverter_spare_stock": "r9reserveops2",
    "battery_reserve_hold": "r9reserveops3",
    "contingency_reserve_fund": "r9reserveops4",
    "reserve_capacity_bid": "r9reserveops5",
    "genset_fuel_reserve": "r9reserveops6",
    "cleaning_water_reserve": "r9reserveops7",
    "crew_reserve_roster": "r9reserveops8",
    "reserve_replacement_schedule": "r9reserveops9",
    "insurance_reserve_estimate": "r9reserveops10",
    "frequency_response_delivery": "r9ancillaryops1",
    "reactive_power_support": "r9ancillaryops2",
    "voltage_control_service": "r9ancillaryops3",
    "black_start_drill": "r9ancillaryops4",
    "inertia_emulation_setting": "r9ancillaryops5",
    "ancillary_service_offer": "r9ancillaryops6",
    "fast_frequency_reserve": "r9ancillaryops7",
    "power_factor_correction": "r9ancillaryops8",
    "ancillary_revenue_settlement": "r9ancillaryops9",
    "grid_support_dispatch": "r9ancillaryops10",
    "carbon_offset_purchase": "r9offsetops1",
    "offset_retirement_certificate": "r9offsetops2",
    "renewable_certificate_sale": "r9offsetops3",
    "emissions_offset_audit": "r9offsetops4",
    "guarantee_origin_transfer": "r9offsetops5",
    "offset_project_diligence": "r9offsetops6",
    "biodiversity_offset_plan": "r9offsetops7",
    "carbon_credit_issuance": "r9offsetops8",
    "offset_shortfall_notice": "r9offsetops9",
    "net_zero_ledger_entry": "r9offsetops10",
    "module_recycling_batch": "r9recyclingops1",
    "glass_recovery_yield": "r9recyclingops2",
    "aluminium_frame_recovery": "r9recyclingops3",
    "hazardous_waste_manifest": "r9recyclingops4",
    "panel_reuse_grading": "r9recyclingops5",
    "recycling_contractor_audit": "r9recyclingops6",
    "battery_recycling_shipment": "r9recyclingops7",
    "silicon_recovery_trial": "r9recyclingops8",
    "end_of_life_provision": "r9recyclingops9",
    "decommissioning_waste_plan": "r9recyclingops10",
    "array_disconnection_record": "r9decommissioningops1",
    "module_dismantling_batch": "r9decommissioningops2",
    "inverter_decommissioning_record": "r9decommissioningops3",
    "mounting_post_extraction": "r9decommissioningops4",
    "buried_cable_recovery": "r9decommissioningops5",
    "land_restoration_survey": "r9decommissioningops6",
    "site_handover_inspection": "r9decommissioningops7",
    "decommissioning_bond_release": "r9decommissioningops8",
    "asbestos_sheet_clearance": "r9decommissioningops9",
    "grid_disconnection_certificate": "r9decommissioningops10",
    "optimizer_retrofit_batch": "r9retrofitops1",
    "inverter_upgrade_record": "r9retrofitops2",
    "bifacial_panel_retrofit": "r9retrofitops3",
    "tracker_controller_retrofit": "r9retrofitops4",
    "monitoring_gateway_retrofit": "r9retrofitops5",
    "battery_storage_retrofit": "r9retrofitops6",
    "dc_combiner_rewiring": "r9retrofitops7",
    "roof_rail_reinforcement": "r9retrofitops8",
    "retrofit_commissioning_test": "r9retrofitops9",
    "retrofit_yield_uplift_review": "r9retrofitops10",
    "islanding_test_record": "r9microgridops1",
    "microgrid_dispatch_schedule": "r9microgridops2",
    "community_load_metering": "r9microgridops3",
    "grid_resynchronisation_test": "r9microgridops4",
    "diesel_displacement_account": "r9microgridops5",
    "snow_load_review_record": "r10snowops1",
    "snow_clearing_round": "r10snowops2",
    "ice_dam_inspection": "r10snowops3",
    "meltwater_drainage_check": "r10snowops4",
    "winter_yield_review": "r10snowops5",
    "coating_thickness_check": "r10corrosionops1",
    "rust_treatment_batch": "r10corrosionops2",
    "galvanising_audit": "r10corrosionops3",
    "anode_replacement_record": "r10corrosionops4",
    "corrosion_rate_review": "r10corrosionops5",
    "bird_deterrent_install": "r10pestops1",
    "nesting_survey": "r10pestops2",
    "rodent_control_visit": "r10pestops3",
    "cable_gnaw_inspection": "r10pestops4",
    "pest_treatment_record": "r10pestops5",
    "harmonic_survey": "r10harmonicsops1",
    "filter_tuning_record": "r10harmonicsops2",
    "flicker_assessment": "r10harmonicsops3",
    "capacitor_bank_check": "r10harmonicsops4",
    "power_quality_report": "r10harmonicsops5",
    "insulation_resistance_test": "r10insulationops1",
    "partial_discharge_survey": "r10insulationops2",
    "cable_ageing_review": "r10insulationops3",
    "joint_replacement_record": "r10insulationops4",
    "sheath_integrity_check": "r10insulationops5",
    "connector_torque_check": "r10connectorops1",
    "mating_audit_record": "r10connectorops2",
    "connector_replacement_batch": "r10connectorops3",
    "contact_resistance_survey": "r10connectorops4",
    "crimp_quality_check": "r10connectorops5",
    "breaker_timing_test": "r10switchgearops1",
    "busbar_inspection_record": "r10switchgearops2",
    "mechanism_service_visit": "r10switchgearops3",
    "sf6_pressure_check": "r10switchgearops4",
    "switchgear_cleaning_record": "r10switchgearops5",
    "oil_analysis_record": "r10transformerops1",
    "cooling_fan_check": "r10transformerops2",
    "tap_changer_service": "r10transformerops3",
    "winding_temperature_review": "r10transformerops4",
    "buchholz_relay_test": "r10transformerops5",
    "relay_injection_test": "r10relayops1",
    "setting_audit_record": "r10relayops2",
    "event_record_review": "r10relayops3",
    "battery_trip_test": "r10relayops4",
    "relay_firmware_update": "r10relayops5",
    "fibre_loss_test": "r10commsops1",
    "radio_survey_record": "r10commsops2",
    "network_latency_review": "r10commsops3",
    "antenna_alignment_check": "r10commsops4",
    "comms_cabinet_service": "r10commsops5",
    "pyranometer_calibration": "r10sensorops1",
    "anemometer_check_record": "r10sensorops2",
    "temperature_sensor_audit": "r10sensorops3",
    "soiling_sensor_cleaning": "r10sensorops4",
    "data_logger_service": "r10sensorops5",
    "iv_curve_trace": "r10ivcurveops1",
    "string_current_comparison": "r10ivcurveops2",
    "tracer_calibration_record": "r10ivcurveops3",
    "bypass_diode_test": "r10ivcurveops4",
    "module_flash_test_batch": "r10ivcurveops5",
    "degradation_rate_review": "r10degradationops1",
    "light_induced_loss_check": "r10degradationops2",
    "potential_induced_review": "r10degradationops3",
    "output_warranty_claim": "r10degradationops4",
    "module_ageing_sample": "r10degradationops5",
    "cctv_camera_check": "r10securityops1",
    "intruder_alarm_test": "r10securityops2",
    "patrol_round_record": "r10securityops3",
    "gate_motor_service": "r10securityops4",
    "security_lighting_audit": "r10securityops5",
    "fence_line_inspection": "r10fencingops1",
    "mesh_repair_batch": "r10fencingops2",
    "post_replacement_record": "r10fencingops3",
    "signage_audit_record": "r10fencingops4",
    "barbed_wire_check": "r10fencingops5",
    "erosion_survey_record": "r10erosionops1",
    "gully_repair_batch": "r10erosionops2",
    "ground_cover_assessment": "r10erosionops3",
    "sediment_fence_check": "r10erosionops4",
    "topsoil_restoration_record": "r10erosionops5",
    "room_airflow_check": "r10ventilationops1",
    "filter_change_record": "r10ventilationops2",
    "room_temperature_review": "r10ventilationops3",
    "louvre_inspection_record": "r10ventilationops4",
    "humidity_control_check": "r10ventilationops5",
    "generator_start_test": "r10generatorops1",
    "fuel_quality_check": "r10generatorops2",
    "load_bank_run_record": "r10generatorops3",
    "fuel_tank_inspection": "r10generatorops4",
    "generator_service_visit": "r10generatorops5",
    "lockout_audit_record": "r10lockoutops1",
    "isolation_verification": "r10lockoutops2",
    "tag_station_check": "r10lockoutops3",
    "hasp_replacement_batch": "r10lockoutops4",
    "stored_energy_review": "r10lockoutops5",
    "snag_list_record": "r10snaggingops1",
    "defect_closure_batch": "r10snaggingops2",
    "handover_walk_record": "r10snaggingops3",
    "punch_item_review": "r10snaggingops4",
    "completion_certificate_check": "r10snaggingops5",
    "data_subject_request": "r10privacyops1",
    "retention_review_record": "r10privacyops2",
    "access_audit_record": "r10privacyops3",
    "consent_record_audit": "r10privacyops4",
    "breach_drill_record": "r10privacyops5",
    "import_declaration_record": "r10customsops1",
    "duty_payment_record": "r10customsops2",
    "origin_certificate_check": "r10customsops3",
    "bonded_warehouse_record": "r10customsops4",
    "tariff_classification_review": "r10customsops5",
    "cycle_count_record": "r10stocktakeops1",
    "variance_review_record": "r10stocktakeops2",
    "obsolescence_check_record": "r10stocktakeops3",
    "bin_location_audit": "r10stocktakeops4",
    "stock_adjustment_record": "r10stocktakeops5",
    "neighbour_notice_record": "r10liaisonops1",
    "community_meeting_record": "r10liaisonops2",
    "complaint_handling_record": "r10liaisonops3",
    "stakeholder_visit_record": "r10liaisonops4",
    "consent_condition_review": "r10liaisonops5",
    "panel_recycling_batch": "r10wasteops1",
    "packaging_waste_record": "r10wasteops2",
    "hazardous_consignment_record": "r10wasteops3",
    "spill_response_drill": "r10wasteops4",
    "waste_transfer_audit": "r10wasteops5",
    "authorisation_renewal_record": "r10competencyops1",
    "refresher_training_batch": "r10competencyops2",
    "competency_assessment_record": "r10competencyops3",
    "permit_holder_audit": "r10competencyops4",
    "induction_completion_record": "r10competencyops5",
    "drawing_register_review": "r10archiveops1",
    "retention_disposal_record": "r10archiveops2",
    "retrieval_audit_record": "r10archiveops3",
    "scan_quality_check": "r10archiveops4",
    "handover_pack_audit": "r10archiveops5",
    "lease_obligation_review": "r10leaseops1",
    "boundary_inspection_record": "r10leaseops2",
    "rent_review_record": "r10leaseops3",
    "wayleave_audit_record": "r10leaseops4",
    "land_restoration_check": "r10leaseops5",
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


def assert_duplicate(engine: Engine, maker: object, record_id: str, entity: str) -> None:
    """Creating the same identifying record twice is refused by code."""
    maker(engine, record_id)  # type: ignore[operator]
    with pytest.raises(errors.RefusalError) as caught:
        maker(engine, f"{record_id}dup")  # type: ignore[operator]
    assert caught.value.code == f"duplicate_{entity}"


def failing_checks(store: Store) -> set[str]:
    """Names of reconciliation checks currently failing."""
    from solarline import checks

    result = checks.run_checks(store, "2027-12-31")
    return {c["check"] for c in result["checks"] if c["status"] == "fail"}


def assert_checks_clean(store: Store, names: tuple[str, ...]) -> None:
    """None of the named checks fail on the seeded records."""
    assert not set(names) & failing_checks(store)


@contextmanager
def assert_refusal(code: str) -> Iterator[object]:
    """The enclosed call is refused with exactly this stable code."""
    with pytest.raises(errors.RefusalError) as caught:
        yield caught
    assert caught.value.code == code


def assert_book_cli(
    run_cli: RunCli,
    key: str,
    entities: tuple[str, ...],
    book_keys: tuple[str, ...],
) -> None:
    """The report command answers with every stated book figure."""
    bootstrap_cli(run_cli)
    cli_site(run_cli)
    for index, entity in enumerate(entities, start=1):
        cli_seed_record(run_cli, entity, f"r8{key}{index}")
    code, out, err = run_cli("--json", "report", key, "--as-of", "2027-12-31")
    assert code == 0, err
    book = json.loads(out)
    for book_key in book_keys:
        assert book_key in book


@contextmanager
def assert_input_error(code: str | None = None) -> Iterator[object]:
    """The enclosed call is refused as unusable input, by code if stated."""
    with pytest.raises(errors.InputError) as caught:
        yield caught
    if code is not None:
        assert caught.value.code == code
