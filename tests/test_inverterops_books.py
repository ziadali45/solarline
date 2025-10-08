"""Inverter operations book, checks and CLI assert outcomes."""

import json

from solarline import reports, services_inverterops
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    assert_checks_clean,
    assert_duplicate,
    bootstrap_cli,
    cli_seed_record,
    cli_site,
    failing_checks,
    make_capacitor_bank,
    make_derating_event,
    make_fan_replacement,
    make_firmware_config,
)


def _seed_inverterops(engine: Engine) -> None:
    make_derating_event(engine, "r8inverterops1")
    engine.transition("derating_event", "r8inverterops1", "reviewed", "boss")
    services_inverterops.close_derating_event(engine, "r8inverterops1", "boss")
    make_fan_replacement(engine, "r8inverterops2")
    engine.transition("fan_replacement", "r8inverterops2", "replaced", "boss")
    services_inverterops.verify_fan_replacement(engine, "r8inverterops2", "boss")
    make_capacitor_bank(engine, "r8inverterops3")
    engine.transition("capacitor_bank", "r8inverterops3", "tested", "boss")
    services_inverterops.accept_capacitor_bank(engine, "r8inverterops3", "boss")
    make_firmware_config(engine, "r8inverterops4")
    engine.transition("firmware_config", "r8inverterops4", "applied", "boss")
    services_inverterops.verify_firmware_config(engine, "r8inverterops4", "boss")


def test_inverterops_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_inverterops(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "inverterops", "2027-12-31")
    assert book["derating_lost_kwh"] == 340
    assert book["fans_replaced"] == 1
    assert book["capacitor_banks_accepted"] == 1
    assert book["firmware_configs_verified"] == 1


def test_inverterops_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_inverterops(seeded_engine)
    assert_checks_clean(
        store,
        (
            "closed_derating_implausible",
            "verified_fan_hours_invalid",
            "accepted_capacitance_low",
            "verified_config_over_rating",
        ),
    )
    store.execute("UPDATE derating_event SET derated_bp = 12000 WHERE id = 'r8inverterops1'")
    assert "closed_derating_implausible" in failing_checks(store)


def test_inverterops_duplicate_refused(seeded_engine: Engine) -> None:
    assert_duplicate(seeded_engine, make_derating_event, "r8inverterops1", "derating_event")
    assert_duplicate(seeded_engine, make_fan_replacement, "r8inverterops2", "fan_replacement")
    assert_duplicate(seeded_engine, make_capacitor_bank, "r8inverterops3", "capacitor_bank")
    assert_duplicate(seeded_engine, make_firmware_config, "r8inverterops4", "firmware_config")


def test_inverterops_cli_report(run_cli: RunCli) -> None:
    bootstrap_cli(run_cli)
    cli_site(run_cli)
    cli_seed_record(run_cli, "derating_event", "r8inverterops1")
    cli_seed_record(run_cli, "fan_replacement", "r8inverterops2")
    cli_seed_record(run_cli, "capacitor_bank", "r8inverterops3")
    cli_seed_record(run_cli, "firmware_config", "r8inverterops4")
    code, out, err = run_cli("--json", "report", "inverterops", "--as-of", "2027-12-31")
    assert code == 0, err
    book = json.loads(out)
    assert "derating_lost_kwh" in book
    assert "fans_replaced" in book
    assert "capacitor_banks_accepted" in book
    assert "firmware_configs_verified" in book
