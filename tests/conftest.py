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


def make_admin(engine: Engine, actor: str = "boss") -> None:
    engine.create(
        "staff",
        actor,
        {"full_name": "Boss", "role": "admin", "email": f"{actor}@example.com"},
        actor,
    )


def make_customer(engine: Engine, customer_id: str = "acme", actor: str = "boss") -> None:
    engine.create(
        "customer",
        customer_id,
        {
            "name": "Acme",
            "kind": "commercial",
            "email": f"{customer_id}@example.com",
            "credit_limit_cents": "50000.00",
        },
        actor,
    )


def make_site(engine: Engine, site_id: str = "site1", actor: str = "boss") -> None:
    engine.create(
        "site",
        site_id,
        {
            "customer_id": "acme",
            "address": "1 Solar Way",
            "latitude_microdeg": "30044000",
            "longitude_microdeg": "31235700",
            "mounting": "roof",
            "usable_area_m2": "400",
            "grid_region": "north",
        },
        actor,
    )


def as_json(text: str) -> object:
    return json.loads(text)


def make_survey(engine: Engine, survey_id: str = "sv1", actor: str = "boss") -> None:
    engine.create(
        "survey",
        survey_id,
        {
            "site_id": "site1",
            "surveyor_id": actor,
            "surveyed_on": "2026-12-20",
            "roof_pitch_deg": "30",
            "azimuth_deg": "180",
            "shading_loss_bp": "1000",
            "structure": "sound",
        },
        actor,
    )


def make_panel(engine: Engine, panel_id: str = "p550", actor: str = "boss") -> None:
    engine.create(
        "panel_model",
        panel_id,
        {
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
        actor,
    )


def make_inverter(engine: Engine, inverter_id: str = "inv10", actor: str = "boss") -> None:
    engine.create(
        "inverter_model",
        inverter_id,
        {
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
        actor,
    )


def make_battery(engine: Engine, battery_id: str = "bat10", actor: str = "boss") -> None:
    engine.create(
        "battery_model",
        battery_id,
        {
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
        actor,
    )


def make_quote(engine: Engine, quote_id: str = "q1", actor: str = "boss") -> None:
    engine.create(
        "quote",
        quote_id,
        {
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
        actor,
    )


def make_project(engine: Engine, project_id: str = "pr1", actor: str = "boss") -> None:
    engine.create(
        "project",
        project_id,
        {
            "site_id": "site1",
            "manager_id": actor,
            "capacity_w": "10000",
            "planned_start": "2027-02-01",
            "planned_finish": "2027-02-12",
            "budget_cents": "9000.00",
            "progress_bp": "0",
        },
        actor,
    )


def seed_site(engine: Engine, actor: str = "boss") -> None:
    """Admin, customer and site: the base most area tests stand on."""
    make_admin(engine, actor)
    make_customer(engine, actor=actor)
    make_site(engine, actor=actor)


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


def cli_customer_attempt(
    run_cli: RunCli, credit: str = "0", actor: str | None = "boss", email: str = "a@acme.example"
) -> tuple[int, str, str]:
    """Attempt the standard Acme customer creation, returning the answer."""
    return run_cli(
        "customer",
        "create",
        "acme",
        "--name",
        "Acme",
        "--kind",
        "commercial",
        "--email",
        email,
        "--credit-limit-cents",
        credit,
        actor=actor,
    )


def cli_customer(run_cli: RunCli, email: str = "a@acme.example", credit: str = "0") -> None:
    """Create the standard Acme customer through the CLI."""
    code, _, err = cli_customer_attempt(run_cli, credit=credit, email=email)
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
    engine: Engine, entity: str, record_id: str, defaults: dict[str, str], over: dict[str, str]
) -> dict[str, object]:
    return create(engine, entity, record_id, **{**defaults, **over})


def make_warranty(engine: Engine, record_id: str = "w1", **over: str) -> dict[str, object]:
    defaults = {
        "site_id": "site1",
        "component": "panel",
        "manufacturer": "Helios",
        "starts_on": "2020-01-01",
        "expires_on": "2025-01-01",
        "cover_limit_cents": "100.00",
    }
    return _make(engine, "warranty", record_id, defaults, over)


def make_invoice(engine: Engine, record_id: str = "inv1", **over: str) -> dict[str, object]:
    defaults = {
        "customer_id": "acme",
        "number": "INV-001",
        "subtotal_cents": "100.00",
        "tax_bp": "2000",
        "total_cents": "120.00",
        "issued_on": "2027-02-12",
        "due_on": "2027-03-14",
    }
    return _make(engine, "invoice", record_id, defaults, over)


def make_milestone(engine: Engine, record_id: str = "ms1", **over: str) -> dict[str, object]:
    defaults = {
        "project_id": "pr1",
        "label": "Signing",
        "share_bp": "3000",
        "amount_cents": "2700.00",
        "due_on": "2027-02-01",
        "trigger": "signing",
    }
    return _make(engine, "milestone", record_id, defaults, over)


def make_spare_part(engine: Engine, record_id: str = "mc4", **over: str) -> dict[str, object]:
    defaults = {
        "sku": "MC4-SET",
        "description": "MC4 pair",
        "category": "connector",
        "reorder_level": "5",
        "unit_cost_cents": "3.50",
    }
    return _make(engine, "spare_part", record_id, defaults, over)


def make_stock_movement(engine: Engine, record_id: str = "sm1", **over: str) -> dict[str, object]:
    defaults = {
        "part_id": "mc4",
        "kind": "receipt",
        "quantity_delta": "50",
        "moved_on": "2027-04-02",
    }
    return _make(engine, "stock_movement", record_id, defaults, over)


def make_meter_reading(engine: Engine, record_id: str = "mr1", **over: str) -> dict[str, object]:
    defaults = {
        "site_id": "site1",
        "channel": "generation",
        "reading_on": "2027-03-15",
        "energy_wh": "42000",
        "quality": "measured",
    }
    return _make(engine, "meter_reading", record_id, defaults, over)


def make_yield_estimate(engine: Engine, record_id: str = "ye1", **over: str) -> dict[str, object]:
    defaults = {
        "site_id": "site1",
        "survey_id": "sv1",
        "capacity_w": "10000",
        "specific_yield_wh_per_w": "1500",
        "system_loss_bp": "1400",
        "annual_yield_wh": "11610000",
        "confidence_bp": "9000",
    }
    return _make(engine, "yield_estimate", record_id, defaults, over)


def make_maintenance_plan(engine: Engine, record_id: str = "mp1", **over: str) -> dict[str, object]:
    defaults = {
        "site_id": "site1",
        "kind": "cleaning",
        "interval_days": "180",
        "next_due_on": "2027-09-01",
        "visit_price_cents": "150.00",
    }
    return _make(engine, "maintenance_plan", record_id, defaults, over)


def make_fault_ticket(engine: Engine, record_id: str = "ft1", **over: str) -> dict[str, object]:
    defaults = {
        "site_id": "site1",
        "category": "inverter",
        "severity": "major",
        "summary": "Offline",
        "reported_on": "2027-04-01",
        "due_on": "2027-04-03",
        "lost_yield_wh": "1000",
    }
    return _make(engine, "fault_ticket", record_id, defaults, over)


def make_task(engine: Engine, record_id: str = "t1", **over: str) -> dict[str, object]:
    defaults = {"title": "Chase", "due_on": "2027-01-15", "priority": "normal"}
    return _make(engine, "task", record_id, defaults, over)


def make_monitoring_alert(engine: Engine, record_id: str = "al1", **over: str) -> dict[str, object]:
    defaults = {
        "site_id": "site1",
        "kind": "offline",
        "raised_on": "2027-04-01",
        "lost_yield_wh": "1000",
    }
    return _make(engine, "monitoring_alert", record_id, defaults, over)


def refuses(call: Callable[[], object]) -> None:
    """Assert a call raises a typed InputError, whatever its code."""
    from solarline.errors import InputError

    with pytest.raises(InputError):
        call()


def make_training_record(engine: Engine, record_id: str = "tr1", **over: str) -> dict[str, object]:
    defaults = {
        "staff_id": "boss",
        "course": "first_aid",
        "completed_on": "2026-03-01",
        "expires_on": "2027-03-01",
        "provider": "MedSafe",
        "passed": "true",
    }
    return _make(engine, "training_record", record_id, defaults, over)


def make_sla_credit(engine: Engine, record_id: str = "sla1", **over: str) -> dict[str, object]:
    defaults = {
        "contract_id": "sc1",
        "period_start": "2027-03-01",
        "period_end": "2027-03-31",
        "measured_availability_bp": "9750",
        "target_availability_bp": "9900",
        "credit_cents": "60.00",
        "reason": "Outage",
    }
    return _make(engine, "sla_credit", record_id, defaults, over)


def make_incident_report(engine: Engine, record_id: str = "ir1", **over: str) -> dict[str, object]:
    defaults = {
        "reported_by_id": "boss",
        "occurred_on": "2027-02-03",
        "kind": "near_miss",
        "severity": "minor",
        "summary": "Dropped tool",
        "lost_days": "0",
    }
    return _make(engine, "incident_report", record_id, defaults, over)


def make_ppe_item(engine: Engine, record_id: str = "ppe1", **over: str) -> dict[str, object]:
    defaults = {
        "staff_id": "boss",
        "kind": "harness",
        "issued_on": "2026-07-15",
        "inspection_due_on": "2027-01-15",
        "fit_checked": "true",
    }
    return _make(engine, "ppe_item", record_id, defaults, over)


def make_assignment(engine: Engine, record_id: str = "as1", **over: str) -> dict[str, object]:
    defaults = {
        "project_id": "pr1",
        "crew_id": "crew-a",
        "starts_on": "2027-02-01",
        "ends_on": "2027-02-05",
        "role": "install",
    }
    return _make(engine, "assignment", record_id, defaults, over)


def make_crew(engine: Engine, record_id: str = "crew-a", **over: str) -> dict[str, object]:
    defaults = {"name": "Alpha", "lead_id": "boss", "size": "4", "specialism": "roof"}
    return _make(engine, "crew", record_id, defaults, over)


def make_contract_renewal(engine: Engine, record_id: str = "cr1", **over: str) -> dict[str, object]:
    defaults = {
        "contract_id": "sc1",
        "offered_on": "2027-06-01",
        "new_ends_on": "2029-02-28",
        "new_annual_fee_cents": "2520.00",
        "uplift_bp": "500",
    }
    return _make(engine, "contract_renewal", record_id, defaults, over)


def make_performance_guarantee(
    engine: Engine, record_id: str = "pg1", **over: str
) -> dict[str, object]:
    defaults = {
        "contract_id": "sc1",
        "guaranteed_yield_wh": "11000000",
        "measurement_years": "1",
        "shortfall_rate_bp": "5000",
        "cap_cents": "1000.00",
        "assessed_on": "2028-03-01",
    }
    return _make(engine, "performance_guarantee", record_id, defaults, over)


def make_goods_receipt(engine: Engine, record_id: str = "gr1", **over: str) -> dict[str, object]:
    defaults = {
        "order_id": "po1",
        "received_on": "2027-02-20",
        "received_by_id": "boss",
        "units_received": "10",
        "units_rejected": "0",
    }
    return _make(engine, "goods_receipt", record_id, defaults, over)
