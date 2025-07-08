"""Carbon accounting book, checks and CLI assert outcomes."""

import json

import pytest

from solarline import checks, errors, reports
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import (
    RunCli,
    bootstrap_cli,
    cli_seed_record,
    cli_site,
    make_avoided_emissions_statement,
    make_carbon_inventory,
    make_embodied_carbon_record,
    make_offset_retirement,
)


def _seed_carbon(engine: Engine) -> None:
    make_carbon_inventory(engine, "r8carbon1")
    from solarline import services_carbon

    services_carbon.verify_carbon_inventory(engine, "r8carbon1", "boss")
    make_embodied_carbon_record(engine, "r8carbon2")
    engine.transition("embodied_carbon_record", "r8carbon2", "checked", "boss")
    from solarline import services_carbon

    services_carbon.accept_embodied_carbon(engine, "r8carbon2", "boss")
    make_offset_retirement(engine, "r8carbon3")
    from solarline import services_carbon

    services_carbon.retire_offset(engine, "r8carbon3", "boss")
    make_avoided_emissions_statement(engine, "r8carbon4")
    from solarline import services_carbon

    services_carbon.issue_avoided_statement(engine, "r8carbon4", "boss")


def test_carbon_book_values(seeded_engine: Engine, store: Store) -> None:
    _seed_carbon(seeded_engine)
    book = reports.run_report(store, seeded_engine.catalog, "carbon", "2027-12-31")
    assert book["carbon_total_kg"] == 32000
    assert book["embodied_carbon_kg"] == 504000
    assert book["offset_tonnes_retired"] == 320
    assert book["avoided_emissions_kg"] == 1938000


def test_carbon_checks_clean_then_drift(seeded_engine: Engine, store: Store) -> None:
    _seed_carbon(seeded_engine)
    result = checks.run_checks(store, "2027-12-31")
    failing = {c["check"] for c in result["checks"] if c["status"] == "fail"}
    assert "verified_carbon_inventory_empty" not in failing
    assert "accepted_embodied_carbon_mismatch" not in failing
    assert "retired_offset_no_tonnes" not in failing
    assert "issued_avoided_emissions_mismatch" not in failing
    store.execute(
        "UPDATE carbon_inventory SET scope1_kg = 0, scope2_kg = 0, scope3_kg = 0 "
        "WHERE id = 'r8carbon1'"
    )
    result = checks.run_checks(store, "2027-12-31")
    failing = {c["check"] for c in result["checks"] if c["status"] == "fail"}
    assert "verified_carbon_inventory_empty" in failing


def test_carbon_duplicate_refused(seeded_engine: Engine) -> None:
    make_carbon_inventory(seeded_engine, "r8carbon1")
    with pytest.raises(errors.RefusalError) as caught:
        make_carbon_inventory(seeded_engine, "r8carbon1dup")
    assert caught.value.code == "duplicate_carbon_inventory"
    make_embodied_carbon_record(seeded_engine, "r8carbon2")
    with pytest.raises(errors.RefusalError) as caught:
        make_embodied_carbon_record(seeded_engine, "r8carbon2dup")
    assert caught.value.code == "duplicate_embodied_carbon_record"
    make_offset_retirement(seeded_engine, "r8carbon3")
    with pytest.raises(errors.RefusalError) as caught:
        make_offset_retirement(seeded_engine, "r8carbon3dup")
    assert caught.value.code == "duplicate_offset_retirement"
    make_avoided_emissions_statement(seeded_engine, "r8carbon4")
    with pytest.raises(errors.RefusalError) as caught:
        make_avoided_emissions_statement(seeded_engine, "r8carbon4dup")
    assert caught.value.code == "duplicate_avoided_emissions_statement"


def test_carbon_cli_report(run_cli: RunCli) -> None:
    bootstrap_cli(run_cli)
    cli_site(run_cli)
    cli_seed_record(run_cli, "carbon_inventory", "r8carbon1")
    cli_seed_record(run_cli, "embodied_carbon_record", "r8carbon2")
    cli_seed_record(run_cli, "offset_retirement", "r8carbon3")
    cli_seed_record(run_cli, "avoided_emissions_statement", "r8carbon4")
    code, out, err = run_cli("--json", "report", "carbon", "--as-of", "2027-12-31")
    assert code == 0, err
    book = json.loads(out)
    assert "carbon_total_kg" in book
    assert "embodied_carbon_kg" in book
    assert "offset_tonnes_retired" in book
    assert "avoided_emissions_kg" in book
