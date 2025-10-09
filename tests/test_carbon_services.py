"""Carbon accounting workflow gates assert outcomes."""

from solarline import services_carbon
from solarline.engine import Engine
from tests.conftest import (
    assert_refusal,
    make_avoided_emissions_statement,
    make_carbon_inventory,
    make_embodied_carbon_record,
    make_offset_retirement,
)


def test_verify_carbon_inventory_gate(seeded_engine: Engine) -> None:
    make_carbon_inventory(
        seeded_engine, "r8carbon1bad", scope1_kg="0", scope2_kg="0", scope3_kg="0"
    )
    with assert_refusal("carbon_inventory_empty"):
        services_carbon.verify_carbon_inventory(seeded_engine, "r8carbon1bad", "boss")
    make_carbon_inventory(seeded_engine, "r8carbon1", year="2028")
    done = services_carbon.verify_carbon_inventory(seeded_engine, "r8carbon1", "boss")
    assert done["state"] == "verified"


def test_accept_embodied_carbon_gate(seeded_engine: Engine) -> None:
    make_embodied_carbon_record(seeded_engine, "r8carbon2bad", declared_total_kg="1000")
    seeded_engine.transition("embodied_carbon_record", "r8carbon2bad", "checked", "boss")
    with assert_refusal("embodied_carbon_mismatch"):
        services_carbon.accept_embodied_carbon(seeded_engine, "r8carbon2bad", "boss")
    make_embodied_carbon_record(seeded_engine, "r8carbon2", batch_ref="MOD-2027-A-2")
    seeded_engine.transition("embodied_carbon_record", "r8carbon2", "checked", "boss")
    done = services_carbon.accept_embodied_carbon(seeded_engine, "r8carbon2", "boss")
    assert done["state"] == "accepted"


def test_retire_offset_gate(seeded_engine: Engine) -> None:
    make_offset_retirement(seeded_engine, "r8carbon3bad", tonnes="0")
    with assert_refusal("offset_tonnes_invalid"):
        services_carbon.retire_offset(seeded_engine, "r8carbon3bad", "boss")
    make_offset_retirement(seeded_engine, "r8carbon3", registry_ref="OFF-991-2")
    done = services_carbon.retire_offset(seeded_engine, "r8carbon3", "boss")
    assert done["state"] == "retired"


def test_issue_avoided_statement_gate(seeded_engine: Engine) -> None:
    make_avoided_emissions_statement(seeded_engine, "r8carbon4bad", avoided_kg="1000")
    with assert_refusal("avoided_emissions_mismatch"):
        services_carbon.issue_avoided_statement(seeded_engine, "r8carbon4bad", "boss")
    make_avoided_emissions_statement(seeded_engine, "r8carbon4", period_start="2027-08-15")
    done = services_carbon.issue_avoided_statement(seeded_engine, "r8carbon4", "boss")
    assert done["state"] == "issued"
